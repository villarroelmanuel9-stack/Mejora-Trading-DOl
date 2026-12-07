"""Foto DOL (plan B): TradingView (webhook) -> foto del gráfico + mensaje -> Telegram.

Con el formato "Telegram + foto", el indicador DOL Engine Pro le manda el aviso DIRECTO a
Telegram (sendPhoto) y Telegram baja la foto de quickchart.io. No hace falta PC.

Este programa es el plan B por si Telegram no acepta la dirección de la foto (es larga):
recibe el mismo aviso, baja la foto él mismo y la sube a Telegram como archivo.

Necesita solo Python 3.9+ (sin librerías extra).

Uso (en tu PC, con el túnel apuntando a este puerto):
    python foto_dol.py                    # lee token_telegram.txt y clave.txt de esta carpeta
    python foto_dol.py --demo --chat -100123...   # manda una foto de ejemplo para probar
    python foto_dol.py --seco             # no manda nada: guarda fotos y textos en fotos_prueba/

URL del webhook en TradingView:  https://TU-TUNEL/tg/TU_CLAVE

Seguridad:
    - El token del bot se lee de token_telegram.txt (o la variable TG_TOKEN). Nunca va en el indicador.
    - Solo se aceptan avisos que llegan a /tg/<clave>; lo demás se ignora.
    - Solo se bajan fotos de https://quickchart.io (máx. 5 MB).
    - Opcional: --chats limita a qué chats o canales se puede publicar.
    - Escucha solo en 127.0.0.1: desde Internet solo se llega por el túnel.
Educativo, no es asesoría.
"""
import argparse
import hmac
import html
import json
import os
import queue
import random
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BODY = 65536
CAPTION_MAX = 1000          # Telegram admite 1024 en el pie de foto
PHOTO_MAX = 5 * 1024 * 1024


def read_secret(name, env):
    v = os.environ.get(env, "")
    p = os.path.join(HERE, name)
    if not v and os.path.exists(p):
        with open(p, encoding="utf-8-sig") as f:
            v = f.read().strip()
    return v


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

    def message(self, chat, text, reply_to=None, html_text=True):
        d = {"chat_id": chat, "text": text, "disable_web_page_preview": True}
        if html_text:
            d["parse_mode"] = "HTML"
        if reply_to:
            d["reply_to_message_id"] = reply_to
        return self._post("sendMessage", json.dumps(d).encode("utf-8"), "application/json")

    def photo(self, chat, png, caption, html_caption=True):
        b = uuid.uuid4().hex
        parts = []
        fields = [("chat_id", str(chat)), ("caption", caption)] + ([("parse_mode", "HTML")] if html_caption else [])
        for k, v in fields:
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8"))
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="dol.png"\r\n'
                     f"Content-Type: image/png\r\n\r\n".encode("utf-8") + png + b"\r\n")
        parts.append(f"--{b}--\r\n".encode("utf-8"))
        return self._post("sendPhoto", b"".join(parts), f"multipart/form-data; boundary={b}")


def fetch_photo(url):
    """Baja la foto que arma el indicador. Solo desde https://quickchart.io."""
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != "quickchart.io":
        raise ValueError("la foto debe venir de https://quickchart.io")
    req = urllib.request.Request(url, headers={"User-Agent": "FotoDOL/2.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(PHOTO_MAX + 1)
    if len(data) > PHOTO_MAX:
        raise ValueError("la foto pesa más de 5 MB")
    if not data.startswith(b"\x89PNG"):
        raise ValueError("quickchart no devolvió una imagen (¿dirección cortada?)")
    return data


def deliver(tg, d, dry):
    chat = str(d["chat_id"])
    html_mode = "text" in d or d.get("parse_mode") == "HTML"
    text = str(d["text"] if "text" in d else d.get("caption", ""))
    png = None
    if isinstance(d.get("photo"), str):
        try:
            png = fetch_photo(d["photo"])
        except Exception as e:      # sin foto igual se manda el texto
            print(f"  no se pudo bajar la foto: {e}")
    stamp = time.strftime("%H:%M:%S")
    if dry:
        os.makedirs(os.path.join(HERE, "fotos_prueba"), exist_ok=True)
        name = os.path.join(HERE, "fotos_prueba", f"dol_{int(time.time() * 1000)}")
        if png:
            with open(name + ".png", "wb") as f:
                f.write(png)
        with open(name + ".txt", "w", encoding="utf-8") as f:
            f.write(text)
        print(f"[{stamp}] (seco) guardado {name}" + (".png/.txt" if png else ".txt (sin foto)"))
        return
    title = text.split("\n", 1)[0]
    if png and len(text) <= CAPTION_MAX:
        r = tg.photo(chat, png, text, html_mode)
    elif png:
        r = tg.photo(chat, png, title, html_mode)
        if r.get("ok"):
            r = tg.message(chat, text, reply_to=r["result"]["message_id"], html_text=html_mode)
    else:
        r = tg.message(chat, text, html_text=html_mode)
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
        server_version = "FotoDOL/2.0"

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
                return self.reply(200, "Foto DOL activo.\n")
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
            if not isinstance(d, dict) or "chat_id" not in d or ("text" not in d and "caption" not in d):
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
    """Un aviso de ejemplo con la misma forma que manda el indicador (foto de quickchart.io)."""
    random.seed(7)
    p, data = 4212.40, []
    for i in range(40):
        o = p
        c = o + random.uniform(-1.2, 1.4)
        data.append("{x:%d,o:%.2f,h:%.2f,l:%.2f,c:%.2f}" % (i * 60000, o, max(o, c) + random.uniform(0, .6),
                                                           min(o, c) - random.uniform(0, .6), c))
        p = c
    cfg = ("{type:'candlestick',data:{datasets:[{data:[" + ",".join(data) + "],color:{up:'#26A69A',down:'#EF5350'},"
           "borderColor:{up:'#26A69A',down:'#EF5350'}}]},options:{scales:{x:{display:false},y:{position:'right',"
           "grid:{color:'#2A2620'},ticks:{color:'#A39B8B'}}},plugins:{legend:{display:false},title:{display:true,"
           "color:'#D9D4C7',text:'XAUUSD 1m EJEMPLO'},annotation:{annotations:{dol:{type:'line',yMin:4232.5,"
           "yMax:4232.5,borderWidth:3,borderColor:'#F0A830',label:{position:'end',display:true,"
           "content:'DOL BFVG 1H 4232.50',backgroundColor:'#F0A830',color:'#000'}}}}}}}")
    url = "https://quickchart.io/chart?v=4&w=500&h=330&bkg=%230F0D09&c=" + quote(cfg, safe="")
    cap = ("<b>🎯 DOL NUEVO ▲ XAUUSD · GOLD (EJEMPLO)</b>\n"
           "Mensaje de prueba de foto_dol.py: si ves esta imagen, el token, el canal y la foto funcionan.\n🕒 prueba")
    return {"chat_id": chat, "parse_mode": "HTML", "photo": url, "caption": cap}


def main():
    p = argparse.ArgumentParser(description="Avisos de DOL Engine Pro a Telegram con foto del gráfico (plan B)")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--puerto", type=int, default=8081)
    p.add_argument("--chats", default="", help="chats/canales permitidos, separados por coma (vacío = cualquiera)")
    p.add_argument("--seco", action="store_true", help="no manda nada: guarda fotos y textos en fotos_prueba/")
    p.add_argument("--demo", action="store_true", help="manda (o guarda con --seco) una foto de ejemplo y termina")
    p.add_argument("--chat", default="", help="chat_id para --demo")
    p.add_argument("--silencioso", action="store_true")
    a = p.parse_args()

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
