# 🤖 Bot DOL para MetaTrader 5 (conectado a TradingView)

```
TradingView (DOL Engine Pro)  ──webhook──▶  túnel HTTPS  ──▶  puente_dol.py (tu PC)  ◀──cada 1 s──  DOL_Bot.mq5 (MT5)
```

1. El **indicador** envía cada señal como JSON:
   - `entry`: COMPRA o VENTA, con entrada, SL y TP.
   - `tp_move`: el TP sigue al DOL.
   - `close`: el DOL se invalidó, o tocó el TP o el SL.
2. El **puente** (`puente_dol.py`) recibe la alerta, revisa la clave y la deja en una cola. Es Python sin instalar nada extra.
3. El **EA** (`DOL_Bot.mq5`) pregunta al puente cada segundo y opera en tu MT5 con sus propias reglas de riesgo.

> ⚠️ **Úsalo primero en una cuenta DEMO.** El EA se niega a operar en una cuenta real salvo que actives *Permitir cuenta REAL*. Ningún bot garantiza ganancias: arriesga como máximo el 1 % por operación. Es educativo, no es asesoría financiera.

## Qué necesitas

- **PC con Windows** y **MetaTrader 5** abiertos mientras el bot trabaje. Para que funcione 24/7 conviene un VPS con Windows.
- **Python 3.9 o superior** (al instalarlo, marca *Add Python to PATH*).
- **TradingView con un plan de pago** (Essential sirve) y la **verificación en dos pasos (2FA) activada**, porque TradingView la exige para usar webhooks.
- **Un túnel HTTPS gratis:** [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/) o ngrok. TradingView solo envía webhooks a direcciones públicas `https://`, y el túnel le da una a tu PC sin abrir puertos del router.

## Instalación paso a paso

### 1. La clave

Inventa una clave larga, por ejemplo 24 letras y números al azar. Va en **tres lugares**: el indicador, el puente y el EA.

**No uses tu contraseña del bróker ni la de TradingView.**

### 2. El puente

1. Descarga el repo (*Code → Download ZIP*) y descomprímelo, por ejemplo en `C:\Trading\Mejora-Trading-DOl`.
2. En la carpeta `bot-metatrader`, crea el archivo `clave.txt` con tu clave en una sola línea.
3. Haz doble clic en **`iniciar_puente.bat`**. Debe aparecer `Puente DOL escuchando en http://127.0.0.1:8080`.
4. Comprueba que funciona: abre <http://127.0.0.1:8080/> en el navegador. Debe mostrar *Puente DOL activo*.

### 3. El túnel (deja esta ventana abierta)

```
cloudflared tunnel --url http://localhost:8080
```

Te muestra una dirección como `https://algo-al-azar.trycloudflare.com`. Tu **URL del webhook** es esa dirección más `/tv`:

`https://algo-al-azar.trycloudflare.com/tv`

> El túnel rápido cambia de dirección cada vez que lo reinicias, y entonces tienes que actualizar la URL en la alerta de TradingView. Para una dirección fija, usa un túnel con nombre de Cloudflare o el dominio estático gratis de ngrok.

### 4. MetaTrader 5

1. Copia `DOL_Bot.mq5` a la carpeta de expertos: *Archivo → Abrir carpeta de datos → MQL5 → Experts*.
2. Ábrelo en **MetaEditor** (F4) y compílalo (F7). Debe terminar con **0 errores**.
3. Permite que el bot hable con el puente: *Herramientas → Opciones → Asesores Expertos*.
   - Marca **Permitir WebRequest para las URL de la lista**.
   - Agrega `http://127.0.0.1:8080`.
4. Arrastra **DOL_Bot** al gráfico del símbolo, por ejemplo XAUUSD.
   - Pon tu **clave**.
   - Si tu bróker usa otro nombre de símbolo (`GOLD`, `XAUUSDm`, `US100`, `BTCUSD`…), ponlo en *Símbolo del bróker*.
5. Activa el botón **Algo Trading** (debe verse verde).
6. En la pestaña *Expertos* debe aparecer `DOL_Bot listo · … · cuenta DEMO` y luego `conectado al puente`.

### 5. TradingView

1. En el gráfico de **1 minuto** con DOL Engine Pro, abre la configuración del indicador.
   - Ve a **🤖 Bot MetaTrader 5**.
   - Activa *Enviar las señales al bot* y pon la **misma clave**.
2. Crea la alerta: *Alerta → Condición: DOL Engine Pro → **Cualquier llamada a la función alert()***.
   - En *Notificaciones*, marca **Webhook URL** y pega `https://…trycloudflare.com/tv`.
3. Cómo saber que todo está conectado:
   - **TradingView → puente:** con el primer aviso del indicador (un DOL nuevo, una zona tocada…), el puente escribe
     `descartado: no es JSON` o similar. Ese aviso no es para el bot, pero confirma que el webhook llega.
   - **Puente → MT5:** en la pestaña *Expertos* debe salir `conectado al puente`.
   - **Señal real:** la primera COMPRA o VENTA sale en el puente como `#1 entry …` y el EA la opera en tu cuenta **DEMO**.
4. Si cambias ajustes del indicador, **vuelve a crear la alerta**. Una alerta guarda la configuración que tenía el
   indicador cuando la creaste.

## Reglas de seguridad del EA

| Ajuste | Por defecto | Qué hace |
|---|---|---|
| Riesgo por operación | 0,5 % | El lote se calcula para perder como máximo esto si toca el SL. Si el lote mínimo arriesga más, **no opera** |
| Máx. operaciones por día | 3 | |
| Pérdida diaria máxima | 2 % | Cuenta lo cerrado y lo flotante del bot. Al llegar, no abre más ese día |
| Máx. posiciones a la vez | 1 | |
| Spread máximo | 15 % del SL | Evita entrar con spread alto: noticias, cierre, fin de semana |
| Desfase máximo | 0,3 R | Si el precio del bróker ya se alejó de la entrada de la señal, **no persigue** |
| Edad máxima de la señal | 60 s | Una alerta que llega tarde se ignora |
| Cuenta real | apagado | Solo opera en DEMO hasta que lo actives tú |
| Mover TP / cerrar al invalidarse | encendido | Sigue al indicador: el TP va al nuevo DOL, y cierra si el DOL se da vuelta |

Cómo pone el SL y el TP:

- Usa las **mismas distancias** de la señal, aplicadas al precio de tu bróker. Así funciona aunque el precio de TradingView (OANDA, Capital.com…) y el de tu bróker difieran unos centavos.
- Cada posición lleva el comentario `DOL <id>`. Por eso un `tp_move` o un `close` solo toca la operación que le corresponde.

## Seguridad del puente

- **Clave:** sin la clave correcta, la señal se descarta. La clave nunca se guarda en el registro `senales_dol.jsonl`.
- **Acceso:** escucha solo en `127.0.0.1`. Desde Internet solo se llega a través del túnel, y únicamente a `/tv` y `/signals`.
- **Mensajes que no son del bot:** los avisos normales del indicador ("DOL nuevo", "zona tocada"…) también llegan al webhook, pero el puente **los ignora**. Solo opera el JSON del bot.
- **Datos guardados:** `clave.txt` y el registro están en `.gitignore`. **Nunca los subas a GitHub.**

## Limitaciones

- **No hay backtest:** el EA no se puede probar en el *Probador de estrategias* de MT5, porque `WebRequest` no funciona ahí. Pruébalo en DEMO en tiempo real.
- **Tiene que estar todo encendido:** si se apaga la PC, MT5, el puente o el túnel, se pierden las señales de ese rato. El EA no ejecuta señales viejas al volver.
- **El indicador corre en los servidores de TradingView.** Lo que ves en tu gráfico y lo que dispara la alerta pueden variar levemente si cambias ajustes después de crear la alerta.
