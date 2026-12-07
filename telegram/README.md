# 📸 Plan B para la foto de Telegram

> **Ya no hace falta para tener foto.** Con el formato **Telegram + foto**, TradingView le manda el aviso directo a
> Telegram (`…/sendPhoto`) y Telegram baja la foto de quickchart.io. La guía está en el
> [README principal](../README.md#-avisos-a-telegram-sin-servidor).
>
> Usa este programa **solo si** con *Telegram* (texto) te llegan los avisos y con *Telegram + foto* no llega nada,
> aun después de bajar *Velas en la foto* a 20–30.

```
TradingView (DOL Pro, "Telegram + foto")  ──webhook──▶  túnel HTTPS  ──▶  foto_dol.py (tu PC)  ──▶  Telegram (canal o chat)
```

El programa recibe el mismo aviso que iría a Telegram, **baja la foto él mismo** desde quickchart.io y la sube a
Telegram como archivo, con el texto debajo. Así Telegram no tiene que abrir la dirección larga de la foto.

> El programa tiene que estar **encendido** (PC o VPS con el túnel abierto). Si está apagado, los avisos de ese rato no llegan.

## Qué necesitas

- Lo que ya tienes funcionando: el **bot de Telegram**, su **token** y el **id del canal** (`-100…`), con el bot como administrador.
- **Python 3.9 o superior** (al instalarlo, marca *Add Python to PATH*). No necesita librerías extra.
- **cloudflared** (gratis), para que TradingView llegue a tu PC: <https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/>

## Instalación

### 1. Archivos (en la carpeta `telegram`)

1. Descarga el repo (*Code → Download ZIP*) y descomprímelo, por ejemplo en `C:\Trading\Mejora-Trading-DOl`.
2. En la carpeta `telegram` crea dos archivos de texto, cada uno con una sola línea:
   - **`token_telegram.txt`**: el token de @BotFather.
   - **`clave.txt`**: una clave inventada de al menos 16 letras y números, sin espacios. Ejemplo: `fotoDol7Kq29xVm4Lp`.

   No uses tu contraseña de TradingView ni la de Telegram. Estos archivos **no se suben a GitHub** (están en `.gitignore`).

### 2. Prueba la foto antes de tocar TradingView

En la carpeta `telegram`, abre una consola (escribe `cmd` en la barra de direcciones del explorador) y ejecuta:

```
python foto_dol.py --demo --chat -1006049702058
```

Usa el id de tu canal. Te debe llegar al canal una **foto de ejemplo** con un DOL dibujado. Si llega, el token, el canal y la foto funcionan.

### 3. Enciende el programa y el túnel (deja las dos ventanas abiertas)

1. Doble clic en **`iniciar_foto.bat`**. Muestra `Foto DOL escuchando en http://127.0.0.1:8081`.
2. En otra consola:
   ```
   cloudflared tunnel --url http://localhost:8081
   ```
   Te da una dirección como `https://algo-al-azar.trycloudflare.com`.

Tu **URL del webhook** es esa dirección + `/tg/` + tu clave:

```
https://algo-al-azar.trycloudflare.com/tg/TU_CLAVE
```

> El túnel rápido cambia de dirección cada vez que lo reinicias, y entonces hay que actualizar la URL en la alerta.
> Para una dirección fija, usa un túnel con nombre de Cloudflare o el dominio estático gratis de ngrok.

### 4. TradingView

1. Ajustes del indicador → **🔔 Alertas**:
   - *Formato de los avisos* = **Telegram + foto**.
   - *Telegram chat_id* = el id de tu canal (`-100…`).
2. **Borra la alerta anterior** y crea una nueva:
   - Condición **DOL Pro** → **Cualquier llamada a la función alert()**.
   - *URL del webhook*: la del paso 3, la que termina en `/tg/TU_CLAVE`, **no** la de `api.telegram.org`.
3. Con el primer aviso (por ejemplo un DOL nuevo), la ventana del programa muestra `enviado a -100… + foto` y el aviso
   aparece en el canal. Para comprobar la foto sin esperar, usa la foto de ejemplo del paso 2.

Si el texto cabe en el pie de foto (1.000 caracteres), sale todo en un solo mensaje. Si es más largo, la foto
sale con el título y el texto completo va justo debajo, como respuesta a la foto. Si la foto no se puede bajar,
igual se manda el texto.

## Si algo no funciona

| Ves… | Qué hacer |
|---|---|
| `Falta el token` | Crea `token_telegram.txt` en la carpeta `telegram` |
| `Crea clave.txt…` | Crea `clave.txt` con 16 letras o números como mínimo |
| `Telegram rechazó el aviso: chat not found` | El id del canal está mal o el bot no es administrador |
| `ignorado: no es JSON` | En el indicador, el formato está en *Texto*. Cámbialo a *Telegram + foto* y vuelve a crear la alerta |
| `no se pudo bajar la foto` | Tu PC no llega a quickchart.io (revisa Internet o el antivirus), o la dirección llegó cortada: baja *Velas en la foto* |
| No llega nada y el programa no muestra nada | Revisa que el túnel esté abierto y que la URL de la alerta termine en `/tg/TU_CLAVE`. Mira el *Registro de alertas* de TradingView |

## Con el bot de MetaTrader al mismo tiempo

Son programas distintos: el puente MT5 usa el puerto 8080 y este el 8081. Abre **un túnel para cada uno** y crea
**dos alertas** del indicador, una con cada URL. Cada programa ignora los mensajes que no son suyos.

## Seguridad

- **Token:** vive solo en `token_telegram.txt` en tu PC. No va en el indicador, ni en la alerta, ni en el chat.
- **Clave:** solo se aceptan avisos que llegan a `/tg/TU_CLAVE`; lo demás recibe "no".
- **Fotos:** solo se bajan de `https://quickchart.io`, y como máximo 5 MB.
- **Chats permitidos:** si quieres, limita a qué chats o canales puede publicar: `python foto_dol.py --chats -1006049702058`.
- **Acceso:** el programa escucha solo en `127.0.0.1`; desde Internet solo se llega a través del túnel.
- **Probar sin enviar:** `python foto_dol.py --seco` guarda las fotos y los textos en `fotos_prueba/` en vez de mandarlos.

Educativo, no es asesoría financiera.
