"""Foto DOL: TradingView (webhook) -> imagen del gráfico + mensaje -> Telegram.

TradingView no puede mandar fotos. Con el formato "Telegram + foto", el indicador
DOL Engine Pro agrega a cada aviso las últimas velas y los niveles (DOL, zona,
entrada, SL, TP, VWAP...). Este programa recibe el aviso, dibuja el gráfico y lo
publica en tu chat o canal con el texto del aviso.

Necesita Python 3.9+ y matplotlib (pip install matplotlib).

Uso (en tu PC, con el túnel apuntando a este puerto):
    python foto_dol.py                    # lee token_telegram.txt y clave.txt de esta carpeta
    python foto_dol.py --demo --chat -100123...   # manda una foto de ejemplo para probar
    python foto_dol.py --seco             # no manda nada: guarda las fotos en la carpeta fotos_prueba

URL del webhook en TradingView:  https://TU-TUNEL/tg/TU_CLAVE

Seguridad:
    - El token del bot se lee de token_telegram.txt (o la variable TG_TOKEN). Nunca va en el indicador.
    - Solo se aceptan avisos que llegan a /tg/<clave>; lo demás se ignora.
    - Opcional: --chats limita a qué chats o canales se puede publicar.
    - Escucha solo en 127.0.0.1: desde Internet solo se llega por el túnel.
Educativo, no es asesoría.
"""
import argparse
import hmac
import html
import io
import json
import math
import os
import queue
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BODY = 65536
CAPTION_MAX = 1000          # Telegram admite 1024 en el pie de foto

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    from matplotlib.patches import Rectangle
    HAVE_MPL = True
except ImportError:          # sin matplotlib se manda solo el texto
    HAVE_MPL = False

# colores (tema oscuro del indicador)
BG, PANEL, GRID, TXT, MUTE = "#14110c", "#1b1711", "#2a241b", "#e8e2d4", "#8c8373"
ACC, UP, DN = "#f5a623", "#3fb68b", "#e05d5d"
STYLE = {   # tipo: (color, grosor, estilo de línea, etiqueta rellena)
    "dol":  (ACC, 2.6, "-", True),
    "nxt":  (ACC, 1.2, ":", False),
    "opp":  ("#9e9e9e", 1.2, "--", False),
    "hit":  (ACC, 1.6, "--", True),
    "en":   ("#e0e0e0", 1.5, "-", True),
    "sl":   ("#ef5350", 1.5, "-", True),
    "tp":   ("#66bb6a", 1.5, "-", True),
    "vwap": ("#b388ff", 1.1, ":", False),
}
ZONES = {"zone": ACC, "zr": "#4aa3df"}
FORCED = {"dol", "zone", "en", "sl", "tp", "hit"}   # siempre dentro del gráfico


def read_secret(name, env):
    v = os.environ.get(env, "")
    p = os.path.join(HERE, name)
    if not v and os.path.exists(p):
        with open(p, encoding="utf-8-sig") as f:
            v = f.read().strip()
    return v


# ─────────────────────────────────────────────────────────────── dibujo ─────
def parse_payload(d):
    tick = float(d.get("tick") or 0.01)
    px = float(d.get("px"))
    bars = []
    for chunk in str(d.get("bars", "")).split(";"):
        parts = chunk.split(",")
        if len(parts) == 4:
            o, h, l, c = (px + int(v) * tick for v in parts)
            bars.append((o, h, l, c))
    levels = []
    for chunk in str(d.get("lv", "")).split(";"):
        parts = chunk.split("|")
        if len(parts) != 4 or not parts[1]:
            continue
        try:
            v1 = float(parts[1])
            v2 = float(parts[2]) if parts[2] else None
        except ValueError:
            continue
        levels.append((parts[0], v1, v2, html.unescape(parts[3])[:40]))
    return tick, px, bars, levels


def fmt_price(v, tick):
    dec = max(0, -int(math.floor(math.log10(tick)))) if tick > 0 else 2
    if abs(v) >= 1000:
        dec = min(dec, 2)
    return f"{v:.{dec}f}"


def render(d):
    """Devuelve los bytes PNG del gráfico, o None si no hay datos suficientes."""
    if not HAVE_MPL:
        return None
    tick, px, bars, levels = parse_payload(d)
    if len(bars) < 5:
        return None
    n = len(bars)
    lo = min(b[2] for b in bars)
    hi = max(b[1] for b in bars)
    rng = max(hi - lo, tick * 10)
    # los niveles cercanos entran en el gráfico; los lejanos quedan en el borde con una flecha
    wlo, whi = lo - 1.6 * rng, hi + 1.6 * rng
    must = [v for k, v1, v2, _ in levels if k in FORCED for v in (v1, v2) if v is not None]
    vals = [v for k, v1, v2, _ in levels if k not in FORCED for v in (v1, v2) if v is not None]
    ylo = min([lo] + must + [v for v in vals if v >= wlo])
    yhi = max([hi] + must + [v for v in vals if v <= whi])
    pad = (yhi - ylo) * 0.08
    ylo, yhi = ylo - pad, yhi + pad

    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=110)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(PANEL)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.tick_params(colors=MUTE, labelsize=8)
    ax.yaxis.tick_right()
    ax.set_xticks([])
    xr = n + 0.5                    # donde terminan las líneas
    ax.set_xlim(-1, n + 14)
    ax.set_ylim(ylo, yhi)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fmt_price(v, tick)))

    # zonas (cajas)
    for k, v1, v2, name in levels:
        if k in ZONES and v2 is not None:
            top, btm = max(v1, v2), min(v1, v2)
            top, btm = min(top, yhi), max(btm, ylo)
            if top > btm:
                col = ZONES[k]
                ax.add_patch(Rectangle((-1, btm), xr + 1, top - btm, facecolor=col, alpha=0.13,
                                       edgecolor=col, linestyle="--", linewidth=0.8))
                ax.text(xr - 0.5, top, name + " ", color=col, fontsize=7.5, va="bottom", ha="right", alpha=0.9)

    # velas
    w = 0.62
    for i, (o, h, l, c) in enumerate(bars):
        col = UP if c >= o else DN
        ax.vlines(i, l, h, color=col, linewidth=0.9)
        ax.add_patch(Rectangle((i - w / 2, min(o, c)), w, max(abs(c - o), tick), facecolor=col, edgecolor=col, linewidth=0.6))

    # niveles (líneas + etiquetas a la derecha, sin que se pisen)
    tags = []
    for k, v1, v2, name in levels:
        if k not in STYLE:
            continue
        col, lw, ls, filled = STYLE[k]
        y = min(max(v1, ylo + pad * 0.3), yhi - pad * 0.3)
        out = "" if ylo < v1 < yhi else (" ↑" if v1 >= yhi else " ↓")
        if not out:
            ax.hlines(v1, -1, xr, color=col, linewidth=lw, linestyles=ls, alpha=0.95)
        tags.append([y, f"{name}{out}  {fmt_price(v1, tick)}", col, filled])
    tags.append([px, f"precio  {fmt_price(px, tick)}", TXT, False])
    ax.hlines(px, n - 1, xr, color=TXT, linewidth=0.8, linestyles="-", alpha=0.6)
    tags.sort(key=lambda t: t[0])
    gap = (yhi - ylo) * 0.055
    for i in range(1, len(tags)):
        if tags[i][0] - tags[i - 1][0] < gap:
            tags[i][0] = tags[i - 1][0] + gap
    for y, label, col, filled in tags:
        ax.text(xr + 0.6, y, label, color=BG if filled else col, fontsize=8, va="center", ha="left",
                fontweight="bold" if filled else "normal",
                bbox=dict(boxstyle="round,pad=0.25", facecolor=col if filled else BG, edgecolor=col, linewidth=0.8))

    sym = str(d.get("sym", ""))[:20]
    clk = str(d.get("clk", ""))[:30]
    head = f"{sym} · {clk}" if clk else f"{sym} · {str(d.get('tf', ''))[:6]}"
    fig.text(0.012, 0.965, head, color=TXT, fontsize=11, fontweight="bold", ha="left", va="top")
    fig.text(0.012, 0.015, "DOL Engine Pro · educativo, no es asesoría", color=MUTE, fontsize=7.5, ha="left", va="bottom")
    fig.subplots_adjust(left=0.01, right=0.93, top=0.9, bottom=0.06)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=BG)
    plt.close(fig)
    return buf.getvalue()


# ─────────────────────────────────────────────────────────────── Telegram ─────
class Telegram:
    def __init__(self, token):
        self.base = f"https://api.telegram.org/bot{token}/"

    def _post(self, method, data, content_type):
        for attempt in range(3):
            req = urllib.request.Request(self.base + method, data=data, headers={"Content-Type": content_type})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                try:
                    body = json.loads(e.read().decode("utf-8"))
                except ValueError:
                    body = {"description": str(e)}
                wait = (body.get("parameters") or {}).get("retry_after")
                if e.code == 429 and wait and attempt < 2:
                    time.sleep(min(int(wait), 30))
                    continue
                return {"ok": False, "description": body.get("description", str(e))}
            except (urllib.error.URLError, TimeoutError) as e:
                if attempt < 2:
                    time.sleep(2)
                    continue
                return {"ok": False, "description": str(e)}
        return {"ok": False, "description": "sin respuesta"}

    def message(self, chat, text, reply_to=None):
        d = {"chat_id": chat, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True}
        if reply_to:
            d["reply_to_message_id"] = reply_to
        return self._post("sendMessage", json.dumps(d).encode("utf-8"), "application/json")

    def photo(self, chat, png, caption):
        b = uuid.uuid4().hex
        parts = []
        for k, v in (("chat_id", str(chat)), ("caption", caption), ("parse_mode", "HTML")):
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="dol.png"\r\n'
                     f"Content-Type: image/png\r\n\r\n".encode("utf-8") + png + b"\r\n")
        parts.append(f"--{b}--\r\n".encode("utf-8"))
        return self._post("sendPhoto", b"".join(parts), f"multipart/form-data; boundary={b}")


def deliver(tg, d, dry):
    chat, text = str(d["chat_id"]), str(d["text"])
    png = None
    if isinstance(d.get("dol"), dict):
        try:
            png = render(d["dol"])
        except Exception as e:      # un dibujo fallido no debe impedir el aviso
            print(f"  no se pudo dibujar: {e}")
    stamp = time.strftime("%H:%M:%S")
    if dry:
        os.makedirs(os.path.join(HERE, "fotos_prueba"), exist_ok=True)
        name = os.path.join(HERE, "fotos_prueba", f"dol_{int(time.time() * 1000)}")
        if png:
            with open(name + ".png", "wb") as f:
                f.write(png)
        with open(name + ".txt", "w", encoding="utf-8") as f:
            f.write(text)
        print(f"[{stamp}] (seco) guardado {name}.png/.txt")
        return
    title = text.split("\n", 1)[0]
    if png and len(text) <= CAPTION_MAX:
        r = tg.photo(chat, png, text)
    elif png:
        r = tg.photo(chat, png, title)
        if r.get("ok"):
            r = tg.message(chat, text, reply_to=r["result"]["message_id"])
    else:
        r = tg.message(chat, text)
    if r.get("ok"):
        print(f"[{stamp}] enviado a {chat}: {html.unescape(title.replace('<b>', '').replace('</b>', ''))}"
              + (" + foto" if png else ""))
    else:
        print(f"[{stamp}] Telegram rechazó el aviso: {r.get('description')}")


def worker(q, tg, dry):
    while True:
        d = q.get()
        try:
            deliver(tg, d, dry)
        except Exception as e:
            print(f"error al enviar: {e}")


# ─────────────────────────────────────────────────────────────── servidor ─────
def make_handler(q, key, chats, quiet):
    route = "/tg/" + key

    class H(BaseHTTPRequestHandler):
        server_version = "FotoDOL/1.0"

        def log_message(self, fmt, *args):
            if not quiet:
                super().log_message(fmt, *args)

        def reply(self, code, text):
            body = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if urlparse(self.path).path == "/":
                return self.reply(200, "Foto DOL activo." + ("" if HAVE_MPL else " (sin matplotlib: solo texto)") + "\n")
            return self.reply(404, "no")

        def do_POST(self):
            path = urlparse(self.path).path
            if not hmac.compare_digest(path.encode(), route.encode()):
                return self.reply(404, "no")
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > MAX_BODY:
                return self.reply(413, "tamaño inválido")
            raw = self.rfile.read(n).decode("utf-8", "replace")
            try:
                d = json.loads(raw)
            except ValueError:
                print(f"[{time.strftime('%H:%M:%S')}] ignorado: no es JSON (¿formato 'Texto' en el indicador?)")
                return self.reply(200, "ignorado")
            if not isinstance(d, dict) or "chat_id" not in d or "text" not in d:
                print(f"[{time.strftime('%H:%M:%S')}] ignorado: no es un aviso de Telegram (p. ej. el JSON del bot MT5)")
                return self.reply(200, "ignorado")
            if chats and str(d["chat_id"]).strip() not in chats:
                print(f"[{time.strftime('%H:%M:%S')}] ignorado: chat {d['chat_id']} no está en --chats")
                return self.reply(200, "ignorado")
            d["chat_id"] = str(d["chat_id"]).strip()
            q.put(d)                # se responde ya: TradingView corta si tardamos
            return self.reply(200, "ok")
    return H


def demo_payload(chat):
    import random
    random.seed(7)
    px, tick, bars = 4218.40, 0.01, []
    p = px - 6
    for _ in range(60):
        o = p
        c = o + random.uniform(-1.2, 1.4)
        h, l = max(o, c) + random.uniform(0, .6), min(o, c) - random.uniform(0, .6)
        bars.append((o, h, l, c))
        p = c
    shift = px - bars[-1][3]
    enc = ";".join(",".join(str(round((v + shift - px) / tick)) for v in b) for b in bars)
    lv = (";dol|4232.50||DOL B BFVG ⊕2 1H 76.8%;zone|4232.50|4230.10|BFVG 1H;opp|4201.00||SSL 15m 31%"
          ";nxt|4248.00||PDH 1D 42%;zr|4214.20|4212.80|BFVG 1m;vwap|4215.20||VWAP")
    text = ("<b>🎯 DOL NUEVO ▲ XAUUSD · Oro (EJEMPLO)</b>\n◆ B  BFVG  ⊕2  1H  76.8%  ✓5/9\n"
            "Mensaje de prueba de foto_dol.py: si ves esta imagen, la foto funciona.\n🕒 prueba")
    return {"chat_id": chat, "text": text, "dol": {"sym": "XAUUSD", "tf": "1m", "clk": "prueba", "tick": tick,
                                                    "px": px, "bars": enc, "lv": lv}}


def main():
    p = argparse.ArgumentParser(description="Avisos de DOL Engine Pro a Telegram con foto del gráfico")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=8081)
    p.add_argument("--chats", default="", help="chats/canales permitidos, separados por coma (vacío = cualquiera)")
    p.add_argument("--seco", action="store_true", help="no manda nada: guarda las fotos en fotos_prueba/")
    p.add_argument("--demo", action="store_true", help="manda (o guarda con --seco) una foto de ejemplo y termina")
    p.add_argument("--chat", default="", help="chat_id para --demo")
    p.add_argument("--silencioso", action="store_true")
    a = p.parse_args()

    if not HAVE_MPL:
        print("⚠ Falta matplotlib: instala con  python -m pip install matplotlib  (sin él solo se manda el texto).")
    token = read_secret("token_telegram.txt", "TG_TOKEN")
    if not a.seco and ":" not in token:
        raise SystemExit("Falta el token: crea token_telegram.txt en esta carpeta con el token de @BotFather (una línea).")
    tg = Telegram(token)

    if a.demo:
        if not a.seco and not a.chat:
            raise SystemExit("Con --demo indica el chat o canal: --chat -100XXXXXXXXXX")
        deliver(tg, demo_payload(a.chat or "0"), a.seco)
        return

    key = read_secret("clave.txt", "DOL_TG_KEY")
    if len(key) < 16 or not key.replace("-", "").replace("_", "").isalnum():
        raise SystemExit("Crea clave.txt con una clave de al menos 16 letras y números (sin espacios). "
                         "Va al final de la URL del webhook: https://TU-TUNEL/tg/TU_CLAVE")
    chats = {c.strip() for c in a.chats.split(",") if c.strip()}
    q = queue.Queue(maxsize=200)
    threading.Thread(target=worker, args=(q, tg, a.seco), daemon=True).start()
    srv = ThreadingHTTPServer((a.host, a.puerto), make_handler(q, key, chats, a.silencioso))
    print(f"Foto DOL escuchando en http://{a.host}:{a.puerto}  ·  webhook: https://TU-TUNEL/tg/<tu clave>"
          + ("  ·  modo SECO (no envía)" if a.seco else ""))
    print("Ctrl+C para detener.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
