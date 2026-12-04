# 📸 Avisos a Telegram con foto del gráfico

```
TradingView (DOL Pro, formato "Telegram + foto")  ──webhook──▶  túnel HTTPS  ──▶  foto_dol.py (tu PC)  ──▶  Telegram (canal o chat)
```

TradingView solo manda **texto** por el webhook: no puede mandar imágenes. Por eso, con el formato
**Telegram + foto**, el indicador agrega a cada aviso:

- las últimas velas (60 por defecto);
- los niveles a dibujar: DOL, zona del DOL, lado opuesto, siguiente objetivo, zona tocada, entrada, SL, TP y VWAP.

El programa `foto_dol.py` dibuja el gráfico y publica en tu canal **la foto con el mensaje completo**.

- Los precios son los mismos de tu gráfico de TradingView.
- La foto es un gráfico dibujado por el programa, no una captura de pantalla de TradingView: muestra las velas y los niveles del aviso, no todos los dibujos del indicador.

> El programa tiene que estar **encendido** (PC o VPS con el túnel abierto). Si está apagado, los avisos de ese rato no llegan.
> Si prefieres no tener nada encendido, usa el formato **Telegram** (solo texto, directo a Telegram).

## Qué necesitas

- Lo que ya tienes funcionando: el **bot de Telegram**, su **token** y el **id del canal** (`-100…`), con el bot como administrador.
- **Python 3.9 o superior** (al instalarlo, marca *Add Python to PATH*).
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
python -m pip install matplotlib
python foto_dol.py --demo --chat -1006049702058
```

Usa el id de tu canal. Te debe llegar al canal una **foto de ejemplo** con un DOL dibujado. Si llega, el token, el canal y el dibujo funcionan.

### 3. Enciende el programa y el túnel (deja las dos ventanas abiertas)

1. Doble clic en **`iniciar_foto.bat`**. Instala matplotlib si falta y muestra `Foto DOL escuchando en http://127.0.0.1:8081`.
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
   - Para probar, activa *Enviar un aviso de PRUEBA*.
2. **Borra la alerta anterior** y crea una nueva:
   - Condición **DOL Pro** → **Cualquier llamada a la función alert()**.
   - *URL del webhook*: la del paso 3, la que termina en `/tg/TU_CLAVE`, **no** la de `api.telegram.org`.
3. Al cerrar la vela, la ventana del programa muestra `enviado a -100… + foto` y el aviso aparece en el canal.
4. Apaga *Enviar un aviso de PRUEBA* y **vuelve a crear la alerta**.

## Qué dibuja cada aviso

| Aviso | En la foto |
|---|---|
| 🎯 DOL nuevo | DOL (naranja, grueso) con su nota y PoT, zona del DOL, lado opuesto (gris), siguiente objetivo (punteado), zona tocada (azul) y VWAP |
| 🟢 COMPRA / 🔻 VENTA | Entrada, SL (rojo), TP = DOL (verde) y VWAP |
| 🧲 Zona tocada | La zona con su número de toque y el VWAP |
| ✅ DOL alcanzado | El nivel que se tomó |
| ⚡ Golpe de tipos / prueba | Velas y VWAP |

El DOL, su zona, la entrada, el SL y el TP **siempre** entran en la foto. Los demás niveles, si están muy lejos, aparecen en el borde con una flecha ↑ o ↓.

Si el texto cabe en el pie de foto (1.000 caracteres), sale todo en un solo mensaje. Si es más largo, la foto
sale con el título y el texto completo va justo debajo, como respuesta a la foto.

## Si algo no funciona

| Ves… | Qué hacer |
|---|---|
| `Falta el token` | Crea `token_telegram.txt` en la carpeta `telegram` |
| `Crea clave.txt…` | Crea `clave.txt` con 16 letras o números como mínimo |
| `Telegram rechazó el aviso: chat not found` | El id del canal está mal o el bot no es administrador |
| `ignorado: no es JSON` | En el indicador, el formato está en *Texto*. Cámbialo a *Telegram + foto* y vuelve a crear la alerta |
| Llega el texto pero sin foto | Falta matplotlib (`python -m pip install matplotlib`), o el formato está en *Telegram* en vez de *Telegram + foto* |
| No llega nada y el programa no muestra nada | Revisa que el túnel esté abierto y que la URL de la alerta termine en `/tg/TU_CLAVE`. Mira el *Registro de alertas* de TradingView |
| Avisos muy largos que fallan | Baja *Velas en la foto* en el indicador (por ejemplo a 40) y vuelve a crear la alerta |

## Con el bot de MetaTrader al mismo tiempo

Son programas distintos: el puente MT5 usa el puerto 8080 y este el 8081. Abre **un túnel para cada uno** y crea
**dos alertas** del indicador, una con cada URL. Cada programa ignora los mensajes que no son suyos.

## Seguridad

- **Token:** vive solo en `token_telegram.txt` en tu PC. No va en el indicador, ni en la alerta, ni en el chat.
- **Clave:** solo se aceptan avisos que llegan a `/tg/TU_CLAVE`; lo demás recibe "no".
- **Chats permitidos:** si quieres, limita a qué chats o canales puede publicar: `python foto_dol.py --chats -1006049702058`.
- **Acceso:** el programa escucha solo en `127.0.0.1`; desde Internet solo se llega a través del túnel.
- **Probar sin enviar:** `python foto_dol.py --seco` guarda las fotos en `fotos_prueba/` en vez de mandarlas.

Educativo, no es asesoría financiera.
