"""Puente DOL: TradingView (webhook) -> MetaTrader 5 (EA DOL_Bot).

Recibe las alertas JSON del indicador DOL Engine Pro y las guarda en una cola.
El EA DOL_Bot de MT5 pregunta cada segundo por señales nuevas y opera en tu cuenta.

Solo usa la biblioteca estándar de Python (3.9+): no hay que instalar nada.

Uso (en la misma PC donde corre MetaTrader 5):
    python puente_dol.py --clave TU_CLAVE_LARGA
    (o la variable de entorno DOL_BOT_KEY)

Rutas:
    POST /tv             <- TradingView (URL del webhook, a través del túnel HTTPS)
    GET  /signals?after=N&key=CLAVE  <- el EA (texto simple, una señal por línea)
    GET  /               <- estado (para comprobar que funciona)

Seguridad:
    - Toda señal debe traer la clave; sin ella se descarta (comparación en tiempo constante).
    - La clave nunca se guarda en el registro.
    - Por defecto escucha solo en 127.0.0.1: desde Internet solo se llega por el túnel.
    - Cuerpo máximo 8 KB; señales repetidas (mismo evento, id y TP) se ignoran.
Educativo. Prueba siempre primero con una cuenta DEMO.
"""
import argparse
import hmac
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

MAX_BODY = 8192
BOOT = int(time.time())         # identifica este arranque del puente (el EA lo usa para no repetir señales)
KEEP = 500                      # señales que se guardan en memoria
EVENTS = {"entry", "tp_move", "close"}
SIDES = {"buy", "sell", ""}


class Queue:
    def __init__(self, log_path):
        self.lock = threading.Lock()
        self.items = []         # dicts con seq
        self.seq = 0
        self.seen = set()
        self.log_path = log_path

    def add(self, sig):
        with self.lock:
            dedup = (sig["ev"], sig["id"], sig["side"], sig["tp"], sig["why"])
            if dedup in self.seen:
                return None
            self.seen.add(dedup)
            self.seq += 1
            sig["seq"] = self.seq
            sig["recv"] = int(time.time())
            self.items.append(sig)
            del self.items[:-KEEP]
            if len(self.seen) > 5 * KEEP:
                self.seen = {(s["ev"], s["id"], s["side"], s["tp"], s["why"]) for s in self.items}
            if self.log_path:
                with open(self.log_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(sig, ensure_ascii=False) + "\n")
            return self.seq

    def after(self, n):
        with self.lock:
            return self.seq, [s for s in self.items if s["seq"] > n]


def clean(raw, key):
    """Valida el JSON del indicador. Devuelve (señal, error)."""
    try:
        d = json.loads(raw)
    except (ValueError, TypeError):
        return None, "no es JSON (mensaje normal del indicador: se ignora)"
    if not isinstance(d, dict) or d.get("bot") != "DOL":
        return None, "no es un mensaje del bot DOL"
    if not hmac.compare_digest(str(d.get("key", "")).encode(), key.encode()):
        return None, "clave incorrecta"
    ev, side = str(d.get("ev", "")), str(d.get("side", ""))
    if ev not in EVENTS or side not in SIDES:
        return None, "evento o lado desconocido"
    try:
        nums = {k: float(d.get(k, 0) or 0) for k in ("entry", "sl", "tp", "price")}
    except (ValueError, TypeError):
        return None, "precios inválidos"
    sid = str(d.get("id", "0"))
    if not sid.isdigit():
        return None, "id inválido"
    if ev == "entry":
        e, sl, tp = nums["entry"], nums["sl"], nums["tp"]
        ok = (side == "buy" and sl < e < tp) or (side == "sell" and tp < e < sl)
        if not ok:
            return None, "entrada con SL / TP incoherentes"
    word = lambda v, n: "".join(ch for ch in str(v) if ch.isalnum() or ch in "._-!")[:n]
    return {"ev": ev, "side": side, "sym": word(d.get("sym", ""), 24), "asset": word(d.get("asset", ""), 12),
            "id": sid[:12], "why": word(d.get("why", ""), 12), **nums}, None


def make_handler(q, key, quiet):
    class H(BaseHTTPRequestHandler):
        server_version = "PuenteDOL/1.0"

        def log_message(self, fmt, *args):
            # the EA asks every second and its address carries the key: those lines are not printed
            if not quiet and not (args and "/signals" in str(args[0])):
                super().log_message(fmt, *args)

        def reply(self, code, text, ctype="text/plain; charset=utf-8"):
            body = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            if urlparse(self.path).path != "/tv":
                return self.reply(404, "no")
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > MAX_BODY:
                return self.reply(413, "tamaño inválido")
            raw = self.rfile.read(n).decode("utf-8", "replace")
            sig, err = clean(raw, key)
            if err:
                print(f"[{time.strftime('%H:%M:%S')}] descartado: {err}")
                # 200 para que TradingView no reintente mensajes que no son para el bot
                return self.reply(200, "ignorado")
            seq = q.add(sig)
            if seq is None:
                print(f"[{time.strftime('%H:%M:%S')}] repetido: {sig['ev']} {sig['side']} id {sig['id']}")
                return self.reply(200, "repetido")
            print(f"[{time.strftime('%H:%M:%S')}] #{seq} {sig['ev']} {sig['side']} {sig['sym']} "
                  f"entrada {sig['entry']} SL {sig['sl']} TP {sig['tp']} {sig['why']}")
            return self.reply(200, "ok")

        def do_GET(self):
            u = urlparse(self.path)
            if u.path == "/":
                last, _ = q.after(10 ** 12)
                return self.reply(200, f"Puente DOL activo. Señales recibidas: {last}\n")
            if u.path != "/signals":
                return self.reply(404, "no")
            qs = parse_qs(u.query)
            if not hmac.compare_digest(qs.get("key", [""])[0].encode(), key.encode()):
                return self.reply(403, "clave incorrecta")
            try:
                after = int(qs.get("after", ["0"])[0])
            except ValueError:
                after = 0
            last, items = q.after(after)
            # Formato para el EA (sin JSON): primera línea "last|seq|ahora|arranque",
            # luego seq|recv|ev|side|sym|entry|sl|tp|id|why
            lines = [f"last|{last}|{int(time.time())}|{BOOT}"]
            for s in items:
                lines.append("|".join(str(s[k]) for k in
                                      ("seq", "recv", "ev", "side", "sym", "entry", "sl", "tp", "id", "why")))
            return self.reply(200, "\n".join(lines) + "\n")
    return H


def main():
    p = argparse.ArgumentParser(description="Puente TradingView -> MetaTrader 5 para DOL Engine Pro")
    p.add_argument("--clave", default=os.environ.get("DOL_BOT_KEY", ""), help="la misma clave puesta en el indicador")
    p.add_argument("--host", default="127.0.0.1", help="127.0.0.1 = solo esta PC (el túnel llega aquí)")
    p.add_argument("--puerto", type=int, default=8080)
    p.add_argument("--registro", default="senales_dol.jsonl", help="archivo de registro ('' = sin registro)")
    p.add_argument("--silencioso", action="store_true")
    a = p.parse_args()
    if len(a.clave) < 16:
        raise SystemExit("Pon una clave de al menos 16 caracteres: --clave TU_CLAVE (la misma que en el indicador).")
    q = Queue(a.registro or None)
    srv = ThreadingHTTPServer((a.host, a.puerto), make_handler(q, a.clave, a.silencioso))
    print(f"Puente DOL escuchando en http://{a.host}:{a.puerto}  ·  webhook: /tv  ·  EA: /signals")
    print("Ctrl+C para detener.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
