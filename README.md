# DOL Engine Pro · Gold (XAUUSD) · versión 1m

**Archivo:** [`DOL_Engine_Pro.pine`](./DOL_Engine_Pro.pine). Es la versión principal. El original `DOL_Engine.pine` se mantiene como v1.

Diseñado para usarse en el **gráfico de 1 minuto**. Los objetivos de liquidez se calculan en **1H** y **15m**, además de los niveles diarios, semanales y de sesión. El DOL **solo aparece cuando la Confirmación es ≥ 80%** (ajustable en *Quality Gates*).

### Qué muestra (estilo TradeAxis DOL Pro)
- **DOL activo**: línea ámbar gruesa dentro de una banda de tolerancia con borde discontinuo, una etiqueta central `1. PDH · 122 bars` y una etiqueta a la derecha `◆ A PDH / 1D 58.3%`. Una línea punteada une el precio con el objetivo.
- **HUD** (arriba a la derecha): `◆ A PDH | precio` · `PoT 120b ████░░ %` · `Confirmation ████ %` · `Distance × 15m ATR ↑` · `Engines 1H · 15m` · `Session ▲ UP → LON-H` · `Order Flow` · **TIMEFRAME BIAS** (4H / 1H / 15m) · **CANDIDATE LADDER** (los siguientes objetivos con su puntuación).
- Si ningún objetivo llega al 80%, el HUD muestra `◇ WAITING ≥ 80%` junto con el mejor candidato del momento.
- **Niveles de liquidez**: PDH/PDL, PWH/PWL, ASIA-H/L, LON-H/L, NY-H/L, BSL/SSL y EQH/EQL de 1H y 15m.
- **Zonas FVG** de 1H y 15m (BFVG alcista, SFVG bajista), con relleno parcial, y el **+ ANCHOR FVG** en el lado opuesto al objetivo.
- **Señales coherentes con el DOL**: solo hay BUY si el DOL activo está **arriba** y SELL si está **abajo**. El **TP es el DOL** y lo sigue mientras mantenga la dirección. La señal y sus líneas **desaparecen** al tocar el DOL (TP), al tocar el SL o si el DOL se gira en contra. Solo hay una señal abierta a la vez. Alertas: *Signal TP*, *Signal SL hit* y *Signal invalidated*.
  - **En el modo Sí o sí** el DOL mostrado sigue a 15m, 1H y 4H, así que el giro después de tocarlo siempre apuntaba
    en contra del DOL y **la señal nunca salía**. Ahora, en ese modo, el TP es la liquidez libre más cercana del lado del
    giro (en el oro, a 10 USD o más) y la operación no se anula porque el DOL mostrado apunte al otro lado.
  - **Qué dicen los datos** (4 semanas de 1m, oro / Nasdaq / BTC): el giro tras tocar un DOL dio **+0,37 R por operación**
    (44 % ganadoras, 36 operaciones, igual en las dos mitades; BTC +1,1 R, oro +0,4 R, Nasdaq −0,9 R — muestra chica).
    Contando solo los DOL *Sí o sí*: 18 operaciones, +0,25 R, y la segunda mitad salió negativa.
    En cambio, **entrar hacia el DOL no tuvo ventaja**: que un DOL se toque el 85 % de las veces no hace ganadora una
    entrada hacia él, porque el precio suele pasar antes por el stop (≈ 0 R por operación).
  - **Killzones:** el filtro *Signals only inside Killzones* ahora viene **apagado**: con él la señal casi no salía y no
    mejoró el resultado (+0,20 R en killzone contra +0,37 R a cualquier hora).
  - El aviso de Telegram de la señal muestra cuánto se gana o se pierde con 0,01 lote hasta el TP y el SL.
- **Señales BUY / SELL en el DOL** (detalle) (ámbar): cuando el precio alcanza un DOL **arriba** se prepara una **SELL** (barrida de liquidez compradora); si el DOL está **abajo**, una **BUY**. La señal sale cuando una vela cierra de vuelta al otro lado del nivel (rechazo), dentro de las 15 velas siguientes, y queda opcionalmente filtrada por desplazamiento. Marca la entrada, el **SL** (extremo de la barrida más un margen) y el **TP** (siguiente liquidez del lado contrario o 2R), con el RR en la etiqueta. Tiene alertas *BUY at DOL* y *SELL at DOL*.
- **Filtros de seguridad** (internos, sin dibujar nada nuevo):
  - Killzones: solo hay señales en Londres (2–5), NY AM (8:30–11) y NY PM (13:30–16).
  - Ventanas de noticias bloqueadas: 8:25–8:40, 9:55–10:05 y 13:55–14:10.
  - Confirmación por **MSS en 1m**: después de la barrida, una vela tiene que cerrar más allá del último swing de 1m.
  - Filtro **premium / discount** (rango de 2 días): SELL solo en premium, BUY solo en discount.
  - **RR mínimo** de 1.5.
  - **Divergencia SMT** opcional, comparando con otro símbolo (por ejemplo ES1! para NQ1!).
  - **PoT conservador**: no cuenta la deriva a favor, recorta la volatilidad un 15% y la reduce fuera de las killzones.
  - La etiqueta muestra `★n/5`: cuántas confluencias se cumplieron (killzone, MSS, desplazamiento, premium/discount, SMT).
- Big trades adaptativos (burbujas) y hot zones de liquidez (ver más abajo).

### 🥇 Solo oro (XAUUSD) + DXY
El indicador está especializado en **oro**. En otro símbolo, el panel muestra `⚠ Symbol · built for XAUUSD`.

| Módulo | Qué hace |
|---|---|
| **Killzones del oro** | Londres 02:00–05:00 · NY AM 08:20–11:00 (apertura COMEX) · NY PM 13:30–15:00 (cierre COMEX). Opening Range 08:20–08:50 |
| **DXY** (`TVC:DXY`; alternativa en tiempo real `CAPITALCOM:DXY`) | Momentum (15 velas, z-score) y tendencia (EMA 200) del dólar → dirección implícita del oro, **ponderada por la correlación en vivo** oro–DXY (60 velas). Si la correlación deja de ser negativa, el DXY no cuenta |
| **DXY en el Score** | El pilar de order flow (15 pts) pasa a ser 9 de flujo + 6 de DXY |
| **9.ª confirmación** | El DXY apoya la dirección del objetivo (`✓x/9`) |
| **SMT inversa con DXY** | El oro hace un nuevo máximo y el DXY no hace un nuevo mínimo (o al revés). SMT con plata opcional (*Also Compare With Silver*) |
| **US10Y** (`TVC:US10Y`) | Si los rendimientos suben, presionan al oro. También se pondera por correlación; la IA decide cuánto pesa |
| **Señales** | Se bloquean si el DXY empuja fuerte en contra (*Block Signals Against a Strong DXY Move*) |
| **Deriva por hora** | Cuánto sube o baja el oro, en promedio, en cada hora de NY (dato para la IA) |
| **Subastas LBMA** | 10:30 y 15:00 Londres: dato para la IA y bloqueo opcional de señales |
| **Niveles redondos de $20** | Objetivos de bajo peso. Solo se dibujan si son el DOL o están en la lista de candidatos |
| **PCE** | Fechas 2027 agregadas al calendario de noticias (BEA) |

En el panel, la fila **DXY** muestra `▼ ρ -0.62 → gold ▲`: hacia dónde va el dólar, la correlación actual y lo que implica para el oro. La IA ahora usa **30 datos**.

**Lo que dice la investigación:** en datos diarios, la correlación oro–DXY suele estar entre -0.7 y -0.85, pero **se rompe en pánicos de mercado** (puede pasar a +0.3/+0.6), y en intradía un estudio la midió mucho más débil (~-0.2). La relación con los rendimientos reales (TIPS) también se debilitó en 2024–2026 por las compras de bancos centrales. Por eso los dos factores se ponderan por la correlación **medida en vivo** y no se asumen fijos. Un estudio encontró que el oro respeta niveles de $20 en una zona de ~$1.

Fuentes: [Gold–dollar correlation, 10-year data](https://copi-tools.com/blog/gold-dollar-correlation/) · [Gold and currency markets, intraday multifractal study (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8566682/) · [Why gold and dollar rise together (2026)](https://fxnx.com/en/blog/why-gold-dollar-now-rise-together) · [Gold vs real yields 1997-2026](https://eco3min.fr/en/gold-vs-real-yields-tips-inverse-correlation-history/) · [Gold and real yields August 2026](https://piptheory.com/research/gold-rally-august-2026-real-yields-marginal-buyer) · [LBMA Gold Price (ICE)](https://www.theice.com/iba/lbma-gold-price) · [SMT divergence gold vs DXY](https://www.tradingview.com/chart/AUDUSD/KTnOEaeW-SMT-Divergent-Example-with-Gold-and-DXY/) · [XAUUSD $20 levels test](https://www.mql5.com/en/blogs/post/775454) · [BEA release schedule](https://www.bea.gov/news/schedule/next-year)

### 💧 Zonas de liquidez (investigación + implementación)
| Concepto | Qué es | En el indicador |
|---|---|---|
| **Liquidity pool** | Stops agrupados detrás de máximos/mínimos, EQH/EQL, extremos de sesión y números redondos | Ya existía: BSL/SSL, EQH/EQL, PDH/PWH/PMH, Asia/Londres/NY/OR, R20 |
| **Trendline liquidity (TLQ)** | 3 mínimos ascendentes (o máximos descendentes) alineados: los stops quedan bajo (o sobre) la línea | **Nuevo:** detectada en 1H y 15m (pendientes parecidas, ±50%), proyectada en el tiempo y eliminada cuando un cierre la cruza. Es un objetivo `TLQ` |
| **IRL ↔ ERL** (ICT) | El precio rota entre liquidez **interna** (FVG / OB) y **externa** (máximos/mínimos, stops) | **Nuevo:** registra el último toque de zona interna y la última barrida externa. Después de una barrida externa favorece objetivos internos, y al revés. Dato para la IA y tooltip `ERL→IRL` |
| **Profundidad de la barrida** | Cuánto se pasa el precio de un nivel al barrerlo. Las fuentes dan cifras dispares ($1–$6 en oro) y recomiendan medirla con el ATR | **Nuevo:** el indicador **aprende** la mecha típica de las barridas en tu oro (EWMA en ATR), y el SL de las señales usa como mínimo 1.2× esa profundidad |
| **Rollover** | El spread del oro se dispara alrededor de las 17:00 NY (21–23 GMT) | Ya existía: sin señales de 16:50 a 18:05 NY |

La IA ahora usa **34 datos**.

Fuentes: [ICT internal & external liquidity](https://innercircletrader.net/tutorials/ict-internal-external-liquidity/) · [IRL & ERL (TradingFinder)](https://tradingfinder.com/education/forex/ict-internal-and-external-range-liquidity) · [Liquidity pool (LuxAlgo)](https://www.luxalgo.com/library/concept/liquidity-pool.md) · [Trendline liquidity (LuxAlgo)](https://www.luxalgo.com/library/concept/trendline-liquidity.md) · [Equal highs/lows as liquidity](https://www.luxalgo.com/library/concept/equal-highs-lows-as-liquidity.md) · [Liquidity Swings (LuxAlgo)](https://www.tradingview.com/script/1S2VOnJP-Liquidity-Swings-LuxAlgo/) · [Gold liquidity sweep depth](https://goldhunts.com/gold-strategies/gold-liquidity-sweep) · [Gold stop loss guide](https://goldenviperea.com/blog/risk-money/good-stop-loss-for-xauusd) · [XAUUSD rollover spreads](https://fxnx.com/en/blog/xauusd-trading-hours-session-range-spread-cost-windows)

### 🌏 Qué mueve al oro en cada sesión (investigación)
| Sesión (hora NY) | Qué la caracteriza | Cómo lo usa el indicador |
|---|---|---|
| **Asia** 20:00–00:00 (Tokio, Shanghái) | Más tranquila: rango mediano ~14.6 frente a ~22 en Londres y NY. Más operaciones "no informadas". Demanda física china (prima de Shanghái, normal $5–15, récord $75 en 2023) | Forma el **rango asiático**, cuyos extremos son liquidez |
| **Londres** 02:00–05:00 | El mayor mercado OTC del oro. Rompe primero el máximo asiático ~53–56% de los días (dato no verificado). Subastas LBMA 10:30 y 15:00 Londres | Detecta el **"Judas"**: qué lado del rango asiático barrió Londres → dato para la IA y `AsiaH✓ / AsiaL✓` en el panel. **Sesgo a la baja histórico alrededor de la subasta PM** (estudio 2001–2013, discutido) → dato direccional para la IA |
| **NY** 08:20–11:00 | Apertura COMEX 08:20 y datos de EE.UU. a las 08:30. NY aporta la mayor parte del rango diario (~53%). El volumen baja durante la tarde de NY (estudio RIETI) | Killzone principal, Opening Range 08:20–08:50 y perfil de volatilidad por hora |
| **Datos de EE.UU.** | NFP > CPI/PCE > FOMC son los más fuertes. Claims (jueves 08:30), ventas minoristas e ISM son secundarios | Calendario oficial + **Jobless Claims cada jueves 08:25–08:45** |
| **Fin de mes / OpEx** | Las opciones de oro de COMEX vencen 4 días hábiles antes de fin de mes. Hay reacomodos de fin de mes | Datos para la IA: **día de OpEx** y **últimos 2 días hábiles del mes** |

> No se pueden leer en TradingView: la prima de Shanghái, el posicionamiento COT o los flujos de ETF (datos diarios o semanales, fuera de Pine). La IA ahora usa **33 datos**.

Fuentes: [Intraday seasonality gold & platinum Tokyo/NY (RIETI)](https://www.rieti.go.jp/jp/publications/dp/17e120.pdf) · [Gold price dynamics around the clock (CBS thesis)](https://research.cbs.dk/en/studentProjects/gold-price-dynamics-around-the-clock/) · [Weekday effects Tokyo/London/NY](https://www.businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/7348/BBS_en_2016_02_Yu.pdf) · [7 years of XAUUSD session statistics](https://www.mql5.com/en/blogs/post/782240) · [XAUUSD volatility by hour and session](https://goldhunts.com/gold-research/xauusd-volatility-study) · [Asian session gold stop hunts](https://www.pro-scalper.com/xauusd-strategies/asian-session-gold-strategy) · [Chinese premium methodology (WGC)](https://www.gold.org/sites/default/files/downloads/2019-01/Chinese-premium-discount-methodology.pdf) · [London PM fix study](https://www.fa-mag.com/news/study-shows-signs-of-bank-gold-price-manipulation-17114.html?page=2) · [LBMA rebuttal](https://www.lbma.org.uk/alchemist/issue-73/has-there-been-a-decade-of-london-pm-gold-fixing-manipulation) · [CME gold options fact card](https://www.cmegroup.com/content/dam/cmegroup/market-regulation/files/gold-futures-and-options-fact-card.pdf)

### ⚡ Rendimiento
- **Plan Essential (por defecto):** modo **Balanced**, con aprendizaje sobre **3000 velas**, una muestra cada 10 velas, cálculo completo de las últimas 150, `calc_bars_count = 6000` y **SMT con plata activado**. En el plan gratuito, cambia *Performance Mode* a **Fast**.
- **Tiempo real, una vez por vela:** con el mercado abierto, los objetivos, los dibujos y el panel se recalculan **al cierre de cada vela de 1m**, no en cada tick. Antes se recalculaban ~40 objetivos y se redibujaban ~40 objetos con cada movimiento de precio (varias veces por segundo), lo que podía superar el límite de 500 ms por bucle en gráficos en vivo. Probado en el servidor de TradingView: el cálculo del historial completo corre sin error en OANDA:XAUUSD y CAPITALCOM:XAUUSD.
- **Sin crear objetos en cada vela:** los candidatos se crean una sola vez (pool de 64) y se **reutilizan**, y las listas temporales se vacían en vez de recrearse. Antes se creaban ~40 objetos nuevos por vela. La limpieza de memoria que eso provocaba podía caer dentro de un bucle y disparar el error **"Loop is too long (> 500 ms)"**.
- Un solo ATR para todo el gráfico (antes se calculaba 3 veces) y `calc_bars_count = 4000`.
- **Fuentes externas solo si se usan:** plata, DXY y US10Y se cargan únicamente cuando están activados. **US10Y viene apagado** por defecto.
- Modo **Fast**: cálculo completo en las últimas **40** velas y muestras de aprendizaje **cada 30**.
- La volatilidad esperada del PoT se recalcula cada 5 velas, y el perfil de volumen da el volumen del camino y la dominancia compradora/vendedora en **una sola pasada**.
- La detección de barridas solo corre en las últimas 2500 velas.
- `calc_bars_count = 5000`: el indicador calcula solo las últimas ~5000 velas, unos 3.5 días en 1m.
- **Reloj de NY en minutos:** una sola lectura de hora por vela reemplaza las búsquedas de sesión (killzones, noticias, Asia/Londres/NY, Opening Range, cierre).
- **Perfil de volumen en caché:** el rango sale de funciones nativas y el perfil se reconstruye cada 15 velas, no en cada una.
- **IA sin listas temporales:** la predicción de cada candidato se calcula directamente, sin crear una lista nueva por candidato.
- **Performance Mode** (por defecto **Fast**): funciona en todos los planes. El plan Basic tiene ~20 s de cálculo. *Balanced* y *Full* aprenden de más historia, pero necesitan un plan pago.
- La volatilidad del PoT se calcula de forma incremental, con un solo cálculo de horario para killzones y otro para noticias.
- SMT apagado por defecto, porque carga un segundo gráfico de 1m. Se activa en *Safety Filters*.

### 🎯 Precisión del DOL (algoritmos)
| Algoritmo | Qué hace |
|---|---|
| **Histéresis / compromiso** | Una vez activo, el DOL se mantiene mientras siga dentro de 10 puntos del umbral. Solo lo reemplaza un objetivo con al menos 10 puntos más de probabilidad. Así no salta ni parpadea |
| **Contador honesto** | Cada DOL activado hoy cuenta como tocado si el precio llega aunque ya no sea el activo. Si un nivel se reactiva, no se cuenta dos veces. La fila muestra `✓ 17 / 22 · 77%` |
| **ADR (rango diario promedio de 10 días)** | Filtro y 8.ª confirmación: descarta objetivos que exigirían más rango del normal en el día |
| **Volatilidad por hora del día** | El PoT usa el perfil de volatilidad por hora de NY (EWMA) a lo largo del horizonte, en vez de una volatilidad fija |
| **Kaufman Efficiency Ratio** | Fuerza de la tendencia hacia el objetivo, usada como dato para la IA |
| **PoT AI (regresión logística en línea, SGD)** | Aprende con cada resultado real qué combinación de PoT, confirmación, confirmaciones, distancia, ADR, tendencia, tipo de nivel, killzone y temporalidad predice el toque. Arranca igual al PoT matemático y se corrige solo, con una regularización que lo mantiene estable |

Por defecto, el DOL aparece solo con **PoT AI ≥ 60%**, **≥ 5 de 8 confirmaciones**, **dentro del ADR** y con la confirmación por encima del umbral automático.

### 📏 Cómo leer los números (importante)
| En el panel | Qué es | Qué NO es |
|---|---|---|
| **Score ≥90 · 85/100** | Puntuación de cuántas condiciones se cumplen | No es una probabilidad de ganar |
| **PoT AI 67%** | Probabilidad de que el precio **toque** el DOL en las próximas 120 velas. Mientras la IA tenga pocos datos dice `learning · n 14` | No dice si tu SL se toca antes |
| **TP before SL ≈ 38%** (en la señal) / **My trade** | Probabilidad de tocar el **TP antes que el SL**, con la volatilidad y la deriva actuales. Sin deriva es SL ÷ (SL + TP): con un 2R gana ~33% de las veces por puro azar | No es una garantía |

**📌 My Trade (manual):** activa *Analyze My Trade* y escribe tu entrada, SL y TP. El panel muestra `My trade ▲ · TP first 41% · RR 2.0`, o `TP reached` / `SL reached`.

### 🎚 Cantidad de DOL (*🎯 Quality Gates → DOL Frequency*)

| Modo | Regla | Para qué |
|---|---|---|
| **Sí o sí** (por defecto) | 15m, 1H y 4H a favor, sin conflicto, plazo **8 h** (una sesión). Distancia: 0,5–1 × ATR de 15m; **oro: 10–20 USD** | Que el DOL que aparece se toque: ~89 % a 0,5–1 ATR; **oro a 10–20 USD, 83 %** (ver abajo) |
| Strict | Score ≥ 80 · PoT AI ≥ 60 % · 5/9 | Pocos DOL, también lejanos |
| Balanced | 70 · 50 % · 4/9 | Equilibrio (era el modo por defecto) |
| More DOLs | 60 · 40 % · 3/9 | Más objetivos, menos acierto |
| Custom | tus valores | |

**Distancia mínima en dinero (*DOL mínimo: ganancia con 0,01 lote*, por defecto 10 USD).** Ningún DOL nuevo aparece
más cerca que esa ganancia, en todos los modos:
- **Oro (XAUUSD en MT5):** 1 lote = 100 onzas, así que **0,01 lote = 1 onza y cada 1,00 de precio = 1 USD**. 10 USD =
  **10,00 de precio = 1.000 puntos de MT5** (con 2 decimales, ej. 4200,55; con 3 decimales son 10.000 puntos).
  En el modo Sí o sí el máximo pasa a ser el doble del mínimo: **DOL de oro entre 10 y 20 USD**.
- **Nasdaq y Bitcoin:** el valor depende del contrato de cada bróker, así que en *Auto* no se aplica. Para usarlo, pon en
  *USD por 1,00 de precio con 0,01 lote* el *Tamaño del contrato* × 0,01 (MT5 → clic derecho en el símbolo → Especificación).
- El HUD (*Distance*) y el aviso de Telegram muestran cuánto se gana con 0,01 lote hasta el DOL.

- **La fila `DOL tocados ≤480b` del HUD** mide en tu gráfico qué % de los DOL que aparecieron se tocó dentro del plazo
  (cada DOL cuenta una vez). Reemplaza a la antigua fila "DOL hit", que medía por Score y no los DOL mostrados.
- **El HUD dice por qué no hay DOL.** Por ejemplo, `◇ WAITING · EQL 15m · TF bias ✖` (las 3 temporalidades no
  coinciden), `far 1.4×ATR` (más lejos que el máximo del modo Sí o sí), `score 66<70`, `PoT 44<50%`, `beyond ADR`, `too close` o `news`.
- **Umbral automático:** en los modos con Score sigue igual; en Sí o sí no se usa, porque su regla ya es la que da el acierto.

#### 🔬 Estudio: ¿qué hace que un DOL se toque "sí o sí"?

No encontré estadísticas confiables publicadas (lo que circula son cifras de vendedores de indicadores), así que se midió
con datos reales: **4 semanas de velas de 1 minuto** (9 nov – 7 dic 2026) de oro (GC), Nasdaq (NQ) y Bitcoin, ~206.000
casos nivel × momento. Liquidez: PDH/PDL, máximos y mínimos de Asia, Londres y NY, swings sin barrer de 15m y 1H.
Se mide si el DOL **se toca dentro de las 4 u 8 horas desde que aparece** (cada DOL una vez), con 15m + 1H + 4H a favor:

| Distancia cuando aparece | Tocados en 4 h | **Tocados en 8 h** |
|---|---|---|
| 0,5–0,75 ATR de 15m | 86 % (oro 88 · Nasdaq 86 · BTC 85) | **93 %** |
| 0,75–1 ATR | 77 % | **87 %** |
| 1–1,5 ATR | 60 % | 76 % |
| 1–2 ATR | 56 % | 72 % |
| 2–3 ATR | 36 % | 63 % |
| **Oro 10–20 USD** (≈ 1–2 ATR) | 64 % (inestable: 71 / 45 por mitad) | **83 %** (estable: 83 / 82) |
| Oro 20–30 USD | 43 % | 57 % |
| Referencia: lo que mostraba antes el indicador (PoT ≥ 50 %, 2 h) | ~53 % | |

En el oro, el ATR de 15m fue ~9 USD (entre 6 y 16), así que 10 USD ≈ 1,1 ATR. Por eso el modo Sí o sí da **8 horas**:
con 4 horas, los DOL de 10 USD o más se tocan mucho menos.

Qué se aprendió:
- **La distancia manda.** El 80 % de los niveles a menos de 0,5 ATR se toca en 2 h; a 1–1,5 ATR, el 42 %.
- **Las temporalidades a favor suman ~13 puntos** (49,5 % con las 3 a favor contra 36 % con ninguna, a igual distancia).
- **La probabilidad teórica (PoT) es algo optimista:** cuando dice 80–90 % se tocó el 78 %. Por eso el modo no se basa en el PoT.
- **No ayudaron:** máximos/mínimos iguales (EQH/EQL: 41,5 % contra 41,4 % de un nivel simple), estar en killzone,
  ni una barrida previa del lado contrario. El impulso hacia el nivel ayuda algo (74 % con un impulso fuerte), pero no basta
  para DOL lejanos.
- **No existe el 100 %.** Cuanto más lejos el DOL, más ganancia pero menos acierto (tabla de arriba). Con la
  configuración por defecto se espera ~83–89 % en 8 horas. Son 4 semanas de un período concreto: revisa la fila
  `DOL tocados` en tu gráfico.

### 🧲 Reacción en zonas: toques + volumen → probabilidad de DOL

Cuando el precio toca una zona del motor, el indicador abre un "episodio". Las zonas son BFVG, SFVG, order blocks y breakers, en 1H o 15m:

- **Toques:** cuenta el 1º, 2º, 3º… Un toque nuevo solo cuenta si el precio salió de la zona antes.
- **Volumen:** mide el delta estimado de las velas dentro de la zona, es decir, qué % fue compra y qué % venta.
- **Resultado:**
  - **REBOTE:** el precio se aleja 1,5 × ATR de 15m, o llega al DOL activo de ese lado.
  - **RUPTURA:** una vela cierra al otro lado de la zona.
  - La vela que decide no entra en la lectura de volumen, para no hacer trampa con el resultado.
- **Aprendizaje:** guarda cada resultado según los toques (1 / 2 / 3+) y el volumen (a favor / neutro / en contra), separado para cada gráfico.
- **Lo que ves:** junto a la zona aparece una etiqueta como `BFVG 15m · toque 2 · vol 62 % compra / 38 % venta · ▲ rebote 58 % · ruptura 42 % (n 14) → DOL PDH`.
- **Alertas:** hay una alerta de toque con la probabilidad (solo si el rebote o la ruptura llega al % que elijas), y `alertcondition` para "Zone touched" y "Zone broken".

**Prueba en XAUUSD de 1m** (≈ 3,5 días, FVG de 15m, 130 episodios):

| | Rebote |
|---|---|
| 1er toque | 33 % |
| 2º toque | 41 % |
| 3er toque o más (n 10, poca muestra) | 30 % |
| **Volumen a favor (≥ 55 %)** | **56 %** |
| Volumen neutro | 35 % |
| **Volumen en contra** | **22 %** |

Lo que más separa un rebote de una ruptura es **hacia dónde va la mayoría del volumen**. El número de toques pesa menos. Son pocos días de datos: el indicador sigue aprendiendo en tu gráfico.

### 🐋 Big Trades adaptativos y Niveles DOM (ideas de ATAS, aproximadas)

Son dos herramientas de la plataforma de order flow ATAS (*Adaptive Big Trades* y *DOM Levels*), reconstruidas
desde cero para TradingView. No se copió código de ATAS: solo la idea.

**Big Trades adaptativos** (burbujas translúcidas: verde = compra agresiva, rosa = venta; colores configurables)
- Cada vela de 1 minuto (o cada intrabar) cuenta como una "operación". Se marca como grande cuando está en el
  **10 % más grande de las últimas 10 velas** (*Top %* y *Memoria adaptativa*) y además supera su **mediana + 1,5 veces
  su dispersión típica** (MAD). La memoria es corta a propósito: el umbral sigue la actividad del momento.
- **Por qué cambió (dic. 2026):** antes era el 8 % de las últimas 40 velas y al menos 1,25 veces la mediana. Revisado en
  TradingView, el volumen de ticks de NAS100 en Capital.com es muy parejo (≈ 250–360 ticks por minuto) y baja de a poco
  durante la noche: 1,25 veces la mediana casi nunca se daba, y en 240 velas solo salieron 2 burbujas (ninguna en las
  últimas 220). Con la regla nueva, en esos mismos datos:

  | Gráfico (1 min) | Burbujas por hora | Máximo sin burbuja |
  |---|---|---|
  | NAS100 Capital.com | ~7 (antes ~0) | 19 velas (antes 220) |
  | Oro OANDA | ~12 | 23 velas |
  | Futuros con volumen real (oro, Nasdaq, BTC) | 10–11 (antes ~6) | ~30 velas (antes ~85) |

- Funciona igual con volumen real o con el volumen de ticks de los CFD (OANDA, Capital.com).
- Como en ATAS, la burbuja **crece con la operación**: cinco tamaños según cuánto supera el umbral (1,3×, 1,8×, 2,6× y 4×).
  Las burbujas medianas o mayores llevan **el volumen escrito** (`1.2K`), en las 40 más recientes.
- Por vela se dibuja la mayor operación, con el color de su lado, en todo el historial. Se pueden ocultar con *Mostrar burbujas*.
- **En vivo:** la vela que se está formando se revisa en cada tick. Su volumen se **proyecta a la vela completa** según
  los segundos que lleva (a los 20 s de una vela de 1m, el volumen se multiplica por 3), así que una vela que viene a ritmo
  de grande muestra su burbuja de inmediato, sin esperar el cierre. Al principio de la vela la proyección es más
  ruidosa, así que pide más (hasta 1,4 veces el umbral en los primeros segundos, bajando a 1 vez al cierre) para que
  la burbuja no aparezca y desaparezca. Si el ritmo baja, igual puede desaparecer antes del cierre. Los umbrales solo
  aprenden de velas cerradas.
  - El volumen de las velas en vivo de los CFD lo arma TradingView con los ticks que recibe, y puede tener otra escala (o
    ser más parejo) que el historial del proveedor. Por eso, **después de 10 velas en vivo, la memoria usa solo velas en
    vivo**. Antes, un umbral aprendido del historial no se alcanzaba en vivo, y las burbujas solo aparecían en velas pasadas.
    En una simulación con el volumen en vivo a 0,3× y más parejo, la regla anterior marcó 2 burbujas en 2 horas y la nueva 12.
- **Resolución** (grupo 🐋):
  - *1 min* (por defecto): siempre lee velas de 1 minuto. En el gráfico de 1m son las mismas velas; en 5m, 15m o 1H usa
    las velas de 1m de adentro. Funciona en cualquier plan.
  - *Velas del gráfico*: usa la vela del gráfico tal cual, en cualquier temporalidad.
  - *30S…1S* exige plan **Plus o superior**. Con un plan menor el indicador se detiene con error.
  - Con intrabar, el **delta pasa a ser real por intrabar**, en vez de estimado por la posición del cierre. Eso mejora el flujo, el CVD y los eventos de todo el indicador.
- **Volumen real:** OANDA solo tiene volumen de ticks. En *Volumen de* puedes poner el futuro:
  - `COMEX:GC1!` (oro), `CME_MINI:NQ1!` (Nasdaq) o `BINANCE:BTCUSDT` (Bitcoin).
  - Los precios se trasladan a tu gráfico restando la diferencia entre futuro y contado.

**🔥 Hot zones · Niveles DOM** (bandas tipo mapa de calor: halo suave, cuerpo y núcleo brillante; de amarillo a rojo
según la fuerza relativa a la zona más fuerte, con la etiqueta `▲ 3.2×  26791.0`)
- TradingView **no da el libro de órdenes**. Se aproxima así: donde hubo una gran operación o una absorción
  (mucho volumen y el precio no pasó) queda un nivel de **liquidez en reposo**.
  - ▲ = demanda / soporte (compradores defendiendo o vendedores absorbidos); ▼ = oferta / resistencia.
  - Vive hasta que una vela cierra al otro lado por más de 0,75 ATR (con 3 velas de gracia), o 720 velas.
    Si tiene más de 499 velas, se dibuja desde 499 velas atrás: en vivo, TradingView no deja dibujar más atrás con este
    indicador (error RE10143, *at #main()*).
  - Los niveles cercanos se suman.
  - Se muestran los 8 más fuertes.

**Cómo suben el acierto**
- **PoT AI:** recibe dos datos nuevos (36 en total) y aprende en tu gráfico cuánto pesa cada uno.
  - *Presión de big trades a favor del DOL.*
  - *Muros DOM entre el precio y el DOL*: frenan el camino.
- **Zonas (BFVG, OB…):** las grandes operaciones dentro de la zona **cuentan doble** en la mayoría de volumen.
  La etiqueta y el aviso muestran `🐋 2 compra / 0 venta`.
- **Telegram:** el aviso de DOL nuevo dice si los big trades van a favor y si hay muros DOM en el camino
  (o *camino libre*).

### ⚠ Conflicto de dirección
Si un objetivo **del lado contrario**, con confirmación ≥ 60 y a más de la distancia mínima, tiene **igual o más PoT AI** que el DOL activo:
- La fila *Engines* del panel cambia a `⚠ CONFLICT ↓ BFVG 1H 85%`.
- La línea del DOL se atenúa y su etiqueta muestra `⚠`.
- Se **bloquean las señales** BUY/SELL en la dirección del DOL mientras dure el conflicto.
- Hay una alerta *DOL conflict*.
- La IA aprende de esto: la probabilidad del lado contrario es su 11.º dato.

### 🧱 Order Blocks, gaps, volumen, aperturas y noticias (v. investigación)
| Módulo | Qué hace | Cómo ayuda a la precisión |
|---|---|---|
| **BuOB / BeOB** (1H y 15m) | Order block = última vela contraria del tramo que rompió estructura (cierre de cuerpo). Calidad 0–1: desplazamiento en ATR, FVG dentro del tramo y volumen relativo | Nuevos objetivos y zonas. La calidad suma profundidad y es un dato para la IA |
| **BuBB / BeBB** (breakers) | Un OB que falla (cierre a través de él) cambia de polaridad. Se elimina cuando se mitiga | Zonas de reacción en la dirección del nuevo flujo |
| **FVG + volumen** | Guarda el volumen relativo de la vela que creó el gap | La IA aprende qué gaps se llenan más. Cada zona muestra su **% de llenado** (PoT AI) |
| **Perfil de volumen** (240 velas, 30 filas) | Volumen en el camino al objetivo (LVN = camino rápido) y en el objetivo (HVN = imán) | 2 datos para la IA |
| **Divergencia de delta** | Nuevo máximo o mínimo sin confirmación del delta acumulado = absorción | Dato para la IA (a favor o en contra del objetivo) |
| **Aperturas** | Opening Range de los primeros 30 min (NQ 09:30, oro 08:20) → **ORH/ORL**. **NDOG/NWOG** (gap de apertura diario y semanal, se encoge al llenarse). **MOP** (apertura de medianoche NY, línea de referencia) | Nuevos objetivos. La posición frente al MOP (premium/discount, Power of 3) es un dato para la IA |
| **Cierre diario** | Sin señales entre 16:50 y 18:05 NY (cierre y reapertura de futuros y oro) | Evita la baja liquidez del cierre |
| **Tendencia** | EMA 50/200 en 1H | Dato para la IA |
| **Calendario de noticias** | FOMC (14:00), CPI y NFP (08:30) con fechas oficiales de **dic 2026 a dic 2027** (Fed / BLS). Bloquea señales y DOL nuevos 30 min antes y después. El panel muestra `📰 CPI in 25 min` | Evita entrar justo antes de los saltos de volatilidad |

> Pine Script **no puede leer noticias** (titulares). Solo usa los horarios oficiales cargados. Hay que actualizarlos a fines de 2027.

**PoT AI ahora usa 19 datos:** los 11 anteriores más el volumen del FVG, la calidad del OB, el camino por el perfil de volumen, el volumen en el objetivo, la divergencia de delta, la posición frente al MOP, la EMA de 1H y la cercanía de noticias.

**Lo que dice la investigación (honesto):**
- No hay estudios verificados de % de llenado de FVG: las cifras publicadas van de ~49% (relleno total) a ~61% (CE/50%) y ~73%, y un test de 38 mil FVG en futuros encontró que vuelven a ellos casi tanto como a niveles al azar. Por eso el indicador **mide el % en tu propio gráfico** en vez de asumirlo.
- En NQ, el rango overnight se rompe ~94% de los días. Cuando la apertura está sobre la mitad del rango, el máximo se rompe primero ~76% de las veces. Solo ~30–35% de los máximos o mínimos de apertura aguantan todo el día.
- "Precio rápido por los LVN, lento en los HVN" es una tendencia conocida, no una regla con estadística publicada.
- Las definiciones de OB, breaker, mitigation, rejection y propulsion block no están estandarizadas. El indicador usa reglas mecánicas fijas.

Fuentes: [ICT order block types](https://www.tradingview.com/chart/XAUUSD/1WNE1w5D-TYPES-OF-ORDER-BLOCKS/) · [LuxAlgo mitigation block](https://www.luxalgo.com/library/concept/mitigation-block.md) · [LuxAlgo propulsion block](https://www.luxalgo.com/library/concept/propulsion-block.md) · [38,114 FVG tested](https://www.nordman-algorithms.com/blog/do-fair-value-gaps-work/) · [FVG fill probability](https://liquidityscan.io/blog/fvg-fill-probability-what-backtests-reveal-about-win-rates) · [NQ overnight range](https://tradingstats.net/overnight-high-low-breakout-strategy/) · [NQ first 30 minutes](https://www.astreka.com/market-insights/does-the-first-30-minutes-predict-the-rest-of-the-nq-trading-day) · [LuxAlgo HVN/LVN](https://www.luxalgo.com/library/concept/high-low-volume-nodes.md) · [Fed FOMC calendar](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm) · [BLS CPI schedule](https://www.bls.gov/schedule/news_release/cpi.htm) · [BLS Employment Situation schedule](https://www.bls.gov/schedule/news_release/empSit.htm)

### ♻️ Lo mejor del indicador anterior ("Trading DOL 1.0 + VP + OF + OB")
| Idea traída | Implementación en DOL Engine Pro |
|---|---|
| Barridas de liquidez ponderadas por **MSS** (100% / 50% / 25%) y por **jerarquía** (sesión 1.1 · día 1.0 · semana 1.25 · mes 1.5) | Detecta mecha más allá de PMH/PML, PWH/PWL, Asia/Londres/NY/OR y PDH/PDL con cierre de vuelta, espera el MSS en 1m (cuerpo ≥ 0.5 ATR) y lo da a la IA, con un decaimiento de 40 velas |
| **PMH / PML** (mes anterior) | Nuevos objetivos de liquidez, con el mayor peso |
| **Eventos de order flow**: delta extremo (>2σ), **absorción**, **agotamiento**, **delta flip** (delta % ≥10 iniciativa / <5 balance) y **divergencia del CVD en pivotes** | Sesgo de eventos que se reduce 10% por vela → dato para la IA |
| **BBR** (Bear Bull Ratio) en modo rango verdadero | Dato para la IA |
| **OB → breaker al cerrar más allá del 50%** (mean threshold) | Regla del motor de 1H y 15m |
| **Unicorn** (breaker + FVG del mismo lado) | Zonas `BuUNI` / `BeUNI` con más profundidad y calidad 1.0 |
| **Perfil compra/venta con delta + POC / VAH / VAL** | Dominancia compradora o vendedora en el camino → dato para la IA. POC, VAH y VAL como objetivos |
| Premium/Discount continuo y **liquidez más allá del objetivo** | 2 datos para la IA |
| **Toque en CE (50%)** | Opción *Zone Target at CE* |
| Tooltip de evidencias **✔ / ✖** | Al tocar la etiqueta del DOL se ve el detalle de cada factor, sin ocupar pantalla |
| Panel MTF "x/4 a favor" | Fila TIMEFRAME BIAS muestra `2/3 ▲` |

**PoT AI ahora usa 25 datos.**

### 🧠 Auto-aprendizaje (retroalimentación)
El indicador **mide sus propios resultados en tu gráfico** (por defecto, las últimas 4000 velas) y se calibra solo:

| Qué aprende | Cómo lo usa |
|---|---|
| Cada 10 velas registra el mejor objetivo y comprueba si el precio lo tocó dentro del horizonte del PoT | **PoT calibrado**: mezcla el modelo con la tasa de acierto real (bayesiano: el modelo cuenta como 10 muestras y luego mandan los datos) |
| % de acierto por nivel de Confirmación (≥70, ≥80, ≥90) | **Umbral automático**: elige el nivel más bajo que alcanza el acierto objetivo (70%). Con pocos datos usa 80 y, si ninguno llega, 90 |
| 7 confirmaciones independientes: sesgo 1H, sesgo 15m, sesgo 4H, order flow, camino libre, confluencia entre temporalidades, killzone | El DOL solo aparece con **≥ 4 de 7** confirmaciones (ajustable) |
| Resultado en R de cada señal según sus estrellas (★0–5), aunque no se muestre | Las configuraciones con **expectativa negativa se ocultan** cuando hay ≥ 8 casos. La etiqueta muestra el % histórico |

El HUD tiene además la fila **DOL today**: `✓ 3 touched / 4 active` muestra cuántos DOL se tocaron y cuántos se activaron desde la apertura. Se reinicia en la apertura del día de trading o, si se elige, a las 09:30 NY, y en ese caso cuenta solo de 09:30 a 16:00. El HUD agrega 2 filas: `DOL hit ≥80 auto · 74% · n 120` y `Signals · 58% · +0.31R · n 12`.

### 📚 Investigación usada
- Los extremos del día anterior se alcanzan en ~90% de las sesiones de NQ, y el rango overnight se rompe ~94% de los días. Por eso se subió la profundidad de PDH/PDL y de las sesiones.
- Las reversiones tras barrida con TP fijo a 2R ganaron entre 26% y 41% en un backtest independiente (sin ventaja), y la ventaja tras barrer el PDH es pequeña (46.9% frente a 43.6%). Por eso el TP es el DOL y no un R fijo, y las configuraciones se filtran por su expectativa medida.
- Los % de acierto publicados por vendedores no son verificables. Por eso el indicador mide en **tu** activo.

### Confirmación (0–100)
| Pilar | Peso | Lógica |
|---|---|---|
| Profundidad de liquidez | 25 | PWH/PWL 22 · PDH/PDL 20 · Sesión 14–15 · EQH/EQL +5 por toque · FVG según tamaño · +5 por cada nivel fusionado entre temporalidades |
| Alineación HTF | 25 | Sesgo 1H (12) + 15m (8) + 4H (5) a favor del objetivo |
| Order flow | 15 | % de compradores/vendedores estimado (delta acumulado) a favor |
| Proximidad | 20 | Distancia en ATR de 15m (máximo 12 ATR) |
| Camino libre | 15 | −5 por cada FVG que bloquea el camino hasta el objetivo |

**PoT** (probabilidad de toque): modelo de difusión con deriva sobre las últimas 200 velas de 1m. Horizonte de 120 velas, con tope del 95%.

---

# DOL Engine · Liquidity Compass

Indicador para TradingView (Pine Script v6) que detecta, puntúa y sigue el **Draw on Liquidity (DOL)**, es decir, el nivel de liquidez hacia el que es más probable que se mueva el precio. Usa conceptos **ICT / Smart Money** y una estimación de **order flow**.

Toma como referencia de diseño y funciones los scripts públicos de [tradeaxis_systems](https://es.tradingview.com/u/tradeaxis_systems/#published-scripts), sobre todo *TradeAxis DOL (Draw on Liquidity)*. Esos scripts son *invite-only* (código cerrado), así que **este código es una implementación propia**, hecha a partir de las descripciones públicas y de la teoría ICT.

> ⚠️ Es una herramienta educativa y de confluencia, no una señal de compra o venta.

---

## 🚀 Cómo verlo en TradingView

1. Abre TradingView y luego el **Editor Pine** (abajo, *Pine Editor*).
2. Copia todo el contenido de [`DOL_Engine.pine`](./DOL_Engine.pine).
3. Pégalo en el editor y reemplaza el código que haya.
4. Pulsa **Guardar** y después **Añadir al gráfico**.
5. Usa un timeframe igual o menor que el de ejecución del modo elegido: Day Trading → 15m o menos, Scalping → 5m o menos, Swing → 1H o menos.

---

## 📚 Conceptos estudiados y cómo se usan

### 1. ICT (Inner Circle Trader)
| Concepto | Qué es | En el indicador |
|---|---|---|
| **BSL / SSL** (Buy/Sell-Side Liquidity) | Stops acumulados por encima de máximos y por debajo de mínimos | Línea en cada pivot high/low sin barrer. Si es barrida, queda punteada y gris |
| **EQH / EQL** | Máximos o mínimos iguales: liquidez "obvia" | Se fusionan dentro de la tolerancia (×ATR) y suben la *densidad* |
| **DOL** (Draw on Liquidity) | El imán del precio, el objetivo institucional | Candidato con la mayor puntuación de 0 a 100 |
| **FVG** (Fair Value Gap) | Desequilibrio de 3 velas | Caja que se va **encogiendo** con el relleno parcial y se elimina con el relleno total |
| **iFVG** (Inversion FVG) | FVG atravesado por un cierre de cuerpo que cambia de polaridad | Cambia de color y el borde pasa a discontinuo. Tiene alerta propia |
| **Order Block** | Última vela opuesta antes del desplazamiento que rompe estructura | Vela con el mínimo (o máximo) más extremo del tramo que hizo el BOS |
| **Breaker Block** | OB invalidado que cambia de polaridad | El OB se convierte en ±BRK cuando un cierre lo atraviesa |
| **BOS / CHoCH** | Ruptura de estructura y cambio de carácter | Confirmados por **cierre de cuerpo**, no por mecha |
| **Premium / Discount** | Encima o debajo del 50% del rango (equilibrium) | Línea EQ + % de posición en el dashboard |
| **PDH / PDL, PWH / PWL** | Máximo y mínimo del día y de la semana anteriores | Candidatos DOL (PDH/PDL) y confluencia (todos) |
| **Sesgo multi-timeframe** | HTF → MTF → LTF alineados | Tabla con el sesgo en 3 temporalidades según el modo |

### 2. Order Flow
TradingView no da datos de *footprint* en Pine estándar, así que el flujo se **estima** por vela:
- **Delta estimado** = volumen × posición del cierre dentro del rango (compradores frente a vendedores).
- **CVD móvil** = suma del delta de las últimas *N* velas, mostrada como "% de compradores".
- **RVOL**: volumen relativo frente a la media de 20 velas.
- **Agresión institucional**: la marcan las burbujas de *Big Trades* (las antiguas barras de desequilibrio se quitaron
  porque las burbujas las reemplazan).

### 3. Otros enfoques famosos (para próximas mejoras)
- **SMC** (Smart Money Concepts): misma base que ICT (estructura, OB, FVG, liquidez).
- **Wyckoff**: acumulación y distribución, *spring* y *upthrust* (equivalentes a barridas de liquidez).
- **Volume Profile**: POC, VAH, VAL, LVN y HVN (TradeAxis usa LVN de 1H).
- **VWAP y bandas**: valor justo intradía.
- **Killzones ICT**: Londres, NY AM, NY PM y Asia.

---

## 🎯 Motor de puntuación (0 – 100)

| Pilar | Peso | Lógica |
|---|---|---|
| **Proximidad** | 35 | `35 × (1 − distancia/MaxATR)`. Los niveles más lejos de *Max ATR Distance* se excluyen |
| **Frescura** | 25 | Decaimiento exponencial con vida media configurable: `25 × 0.5^(edad/half-life)` |
| **Confluencia** | 25 | +10 alineado con el sesgo HTF · +7 cerca de PDH/PDL/PWH/PWL · +4 lógica premium/discount · +4 order flow a favor |
| **Densidad** | 15 | EQH/EQL (+5 por toque) · tamaño del FVG en ATR · RVOL de la vela del OB |

**PoT % (Probability of Touch)**: estimación heurística, con tope del 95%. Se calcula con la distancia en ATR, la alineación con el sesgo HTF y el order flow. Se recalcula en tiempo real.

El candidato con la mayor puntuación es el **DOL principal** (caja o línea dorada, flecha y etiqueta). El mejor del lado contrario aparece como **alt**.
Cuando el precio alcanza el DOL, queda un **ghost trail** (`✓ DOL`) como registro histórico.

---

## 🎨 Diseño
Estilo "terminal" oscuro y minimalista, con fuente monoespaciada:
- Cian `#00E5FF` para lado comprador y zonas alcistas · Magenta `#FF2E88` para lado vendedor y zonas bajistas.
- Ámbar `#FFC400` para el DOL activo · Gris `#5D6B82` para lo mitigado o neutral.
- Las zonas tocadas se atenúan; las invertidas (iFVG/BRK) tienen borde discontinuo.
- Todos los colores se pueden cambiar en *Theme*.

## 📈 Macro dentro del indicador: bonos, Fed y riesgo
En el grupo **💵 DXY · Yields · Risk** (activado por defecto con *Use Macro*), DOL Gold Pro calcula una
puntuación macro del oro de **−100 a +100** (positiva = empuja el oro al alza) y la mezcla con el DXY
(60 % DXY · 40 % macro). Esa mezcla entra en la puntuación, en la 9.ª confirmación y en el aprendizaje del PoT AI.

| Componente | Fuente (tiempo real) | Lectura |
|---|---|---|
| Bono a 2 años (45 %) | `TVC:US02Y` | Rendimiento ▲ → oro ▼. Pierde peso si la correlación oro-bono se vuelve positiva. |
| Golpe de tipos | `TVC:US02Y` | ≥ 5 pb en ~5 min (NFP, CPI, Fed): no hay señales durante 15 min (*Block Signals During a Rates Shock*) y salta la alerta. |
| Fed (15 %) | `TVC:US03MY` | Cambio del día en la letra a 3 meses: sube = Fed más dura → oro ▼. (`CBOT:ZQ1!` no está autorizado sin datos de CME.) |
| Riesgo (40 %) | `TVC:VIX` + `OANDA:SPX500USD` | VIX ▲ y bolsa ▼ = huida al refugio → oro ▲. Si el oro cae a la vez se marca **liquidation** y no cuenta. |

`CBOE:VIX`, `ES1!` y `SPX` van 10–15 min tarde en TradingView; por eso se usan `TVC:VIX` y el CFD del S&P.
Una fuente sin dato reciente (por ejemplo el VIX de noche) deja de contar sola. No dibuja nada nuevo:
la fila **DXY · Macro** del HUD muestra `M ▲/▼/⚡` con la puntuación, y la etiqueta del DOL detalla
2Y, Fed, VIX y S&P. Alerta: *Avisar: golpe de tipos* (grupo 🔔 Alertas) o la condición fija *Rates shock (2Y)*.

## 🔔 Alertas
**Para que te avise cuando aparece un DOL con su PoT:** en TradingView, Alt + A → Condición **DOL Pro** →
**"Cualquier llamada a la función alert()"** → activa "Notificación en la app" → Crear. En los ajustes del
indicador, grupo **🔔 Alertas**, eliges qué manda ese aviso:

| Ajuste | Qué trae el aviso |
|---|---|
| Avisar: DOL nuevo (con PoT) · *solo si PoT AI ≥ %* | Ficha completa del DOL (ver abajo), con la ganancia hasta el DOL con 0,01 lote |
| Avisar: señales COMPRA / VENTA | Entrada, SL, TP (el DOL), RR, seguridad ★, VWAP y el DOL con su PoT |
| Avisar: golpe de tipos | Movimiento del 2Y y hacia dónde empuja al activo |
| Avisar: zona tocada (**apagado** por defecto) | Zona, nº de toque, % de rebote o ruptura y volumen compra/venta |
| Avisar: DOL alcanzado | Qué liquidez se tomó, el nivel y el precio |

Todos los avisos terminan con la **hora de Chile** y la temporalidad del gráfico.

**Para que no suene todo el rato:**
- **El mismo DOL se avisa una sola vez por día.** Si el indicador cambia de objetivo y vuelve al anterior, no repite el aviso.
- **Tiempo mínimo entre avisos de DOL nuevo:** 30 minutos por defecto (*… mínimo entre avisos de DOL*).
- **Los avisos de zona tocada vienen apagados:** las zonas se tocan muchas veces al día.
- **Los DOL ahora están más lejos** (en el oro, al menos 10 USD con 0,01 lote) y el modo Sí o sí deja pasar pocos al día,
  así que hay muchos menos avisos.

Para recibir solo los DOL, deja activado únicamente el primero. La alerta guarda los ajustes del momento en
que la creas: si los cambias, vuelve a crearla. También están las alertas fijas (`alertcondition`):
*DOL ≥ threshold active*, *DOL target reached*, *BUY/SELL at DOL*, *Signal TP/SL/invalidated*, *DOL conflict*,
*Zone touched / broken* y *Rates shock (2Y)* (con mensaje genérico, sin PoT).

> **Límite de tamaño de TradingView:** un indicador compilado puede tener como máximo 100.256 *tokens*. Al llegar a
> 101.409 con los big trades, se recortó código repetido (sin cambiar resultados) y se quitaron dos opciones que venían
> apagadas: *BOS / MSS (chart TF)* y *Mark Volume Imbalance Bars* (las burbujas de big trades la reemplazan). Quedó en
> unos 96.000 estimados.

### 📲 Avisos a Telegram (sin servidor)

TradingView le manda el aviso **directo a la API de Telegram**: no hace falta PC encendida ni programa extra.
Con el formato **Telegram + foto**, cada aviso llega como **foto del gráfico con el texto debajo**:

<img src="ideas/telegram_foto_ejemplo.png" width="420" alt="Ejemplo de aviso de DOL nuevo con foto: velas, DOL, SL y TP del giro, VWAP, y las razones debajo">

(Ejemplo con velas reales de oro; los niveles y los datos del texto son de ejemplo.)

Qué trae el aviso de un DOL nuevo:

| Parte | Qué dice |
|---|---|
| Título | `🎯 DOL NUEVO ▼ XAUUSD · GOLD` |
| `◆` | La misma etiqueta del DOL n.º 1 del gráfico: nota, nombre, temporalidad, ⊕ niveles fusionados, precio, PoT AI y confirmaciones |
| 📏 | Distancia en precio y en ATR de 15m. En oro, también cuánto es con **0,01 lote** (USD) |
| ✅ Por qué puede tocarlo | Solo lo que se cumple: cuántas temporalidades van a favor (con las 3, el % de toque que dio el estudio para esa distancia), el % medido en tu gráfico, flujo de órdenes, big trades, DXY / macro, camino sin muros DOM, varios niveles juntos |
| ⚠ En contra | Conflicto con el lado opuesto, muros DOM en el camino, noticia a menos de 90 min (solo si hay) |
| 📍 Dónde entrar | El plan que salió mejor en las pruebas, con SL, TP y RR (ver abajo) |
| 🕒 | Hora de Chile y temporalidad |

**📍 Dónde entrar, según las pruebas** (4 semanas de velas de 1 min en oro, Nasdaq y BTC):

- **Ir hacia el DOL apenas aparece** (a mercado o esperando un retroceso) dio **≈ 0 R**: el DOL se suele tocar,
  pero en el camino hay retrocesos que saltan el SL. Por eso el aviso no lo recomienda. Si ya estás dentro a favor, el DOL sirve de TP.
- **Esperar a que toque el DOL y entrar en el giro** (MSS hacia el otro lado), con el SL detrás de la barrida y el TP en la liquidez
  más cercana del otro lado: **BTC +1,1 R por operación (17 casos), oro +0,4 R (9 casos), Nasdaq −0,9 R (10 casos)**.
  Son muestras chicas: tómalo como pista, no como garantía. En Nasdaq el aviso dice que no sirvió.
- La foto dibuja ese plan: **SL giro** (rojo) y **TP giro** (verde), además del **DOL** (naranja) y el **VWAP** (lila, punteado).

**Configuración (una sola vez):**

1. **Crea tu bot:** en Telegram abre **@BotFather** → `/newbot` → ponle nombre. Te da un **token**
   (algo como `123456:ABC-…`). **Guárdalo tú; no lo pegues en ningún chat, ni aquí ni en el indicador.**
2. **Habla con tu bot:** búscalo por su nombre y mándale `/start` (si no, Telegram no le deja escribirte).
3. **Tu chat_id:** escríbele a **@userinfobot**; te responde con tu `Id` (un número). Para un grupo o canal,
   agrega tu bot ahí; el id empieza con `-100`.
4. **TradingView:** activa la **verificación en dos pasos** (Perfil → Ajustes → Seguridad). Es obligatoria
   para usar webhooks, y los webhooks necesitan un plan de pago (Essential sirve).
5. **Indicador:** ajustes → **🔔 Alertas**:
   - *Formato de los avisos* = **Telegram + foto** (foto + texto) o **Telegram** (solo texto).
   - *Telegram chat_id* = tu número, o el id del canal (`-100…`).
   - Deja activados los avisos que quieras recibir (para solo DOL, deja únicamente *DOL nuevo*).
6. **Crea la alerta** en el gráfico (Alt + A):
   - Condición: **DOL Pro** → **Cualquier llamada a la función alert()**.
   - Notificaciones → marca **URL del webhook** y escribe la que corresponde a tu formato:

     | Formato | URL del webhook |
     |---|---|
     | Telegram + foto | `https://api.telegram.org/bot<TU_TOKEN>/sendPhoto` |
     | Telegram | `https://api.telegram.org/bot<TU_TOKEN>/sendMessage` |

     Reemplaza `<TU_TOKEN>` por el token de BotFather, sin los signos `< >`. Si el formato y el final de la URL
     no coinciden, Telegram rechaza el aviso y no llega nada.
   - Crear.
7. Listo: al cerrar la vela en que aparece un DOL te llega el mensaje.

**Si no funciona, prueba por partes (en el navegador, con tu token en lugar de `<TU_TOKEN>`):**

| Prueba | Si responde… | Qué pasa |
|---|---|---|
| `https://api.telegram.org/bot<TU_TOKEN>/getMe` | `"ok":true` | El token está bien |
| | `401 Unauthorized` / `Not Found` | Token mal copiado: falta `bot` delante, sobra un espacio, o se cortó. En @BotFather → `/mybots` → tu bot → *API Token* lo copias de nuevo |
| `…/sendMessage?chat_id=<TU_ID>&text=hola` | llega "hola" | Token y chat_id bien: el problema está en TradingView |
| | `chat not found` | No le mandaste `/start` a tu bot, o el chat_id no es el tuyo |
| | `bot was blocked by the user` | Desbloquea el bot en Telegram |

Si el navegador funciona pero no llega nada desde TradingView: mira el **Registro de alertas** (si dice que el
webhook falló, revisa la URL), confirma que la 2FA está activa, que el plan permite webhooks y que creaste la
alerta **después** de poner el formato Telegram y el chat_id.

**Sobre la foto:**

- TradingView no puede sacar capturas de pantalla. La foto la dibuja **quickchart.io** (gratis, sin cuenta) con las
  últimas velas del aviso (*Velas en la foto*, 40 por defecto) y sus niveles; Telegram la baja de ahí y la publica.
  Es un gráfico del aviso, no una captura: no trae todos los dibujos del indicador.
- Qué dibuja cada aviso:

  | Aviso | En la foto |
  |---|---|
  | 🎯 DOL nuevo | DOL (naranja), su zona, SL y TP del giro, VWAP |
  | 🟢 COMPRA / 🔻 VENTA | Entrada, SL, TP y VWAP |
  | 🧲 Zona tocada | La zona y el VWAP |
  | ✅ DOL alcanzado | El nivel que se tomó |
  | ⚡ Golpe de tipos | Velas y VWAP |

- **Si con *Telegram* te llegan los avisos y con *Telegram + foto* no llega nada:** revisa que la URL termine en
  `/sendPhoto`. Después baja *Velas en la foto* a 20–30 y vuelve a crear la alerta: la dirección de la foto se acorta.
  Si aun así no llega, usa el plan B, el programa [`telegram/foto_dol.py`](telegram/README.md) en tu PC: recibe el
  aviso, baja la foto y la sube a Telegram él mismo.

**Bueno saber:**

- Una alerta guarda los ajustes que tenía el indicador al crearla. Si cambias algo, **vuelve a crearla**.
- Una alerta vigila **un símbolo**. Para oro, Nasdaq y Bitcoin crea una en cada gráfico.
- Con los formatos de Telegram, el aviso que ves en la app de TradingView se ve como JSON (con una dirección larga si
  lleva foto). Es normal: lo bonito llega a Telegram.
- **Bot MT5 a la vez:** crea **dos alertas** del mismo indicador, una con la URL de Telegram y otra con la del
  puente (`…/tv`). El puente ignora los mensajes de Telegram, y Telegram rechaza en silencio el JSON del bot.
- Si no llega nada: revisa que le mandaste `/start` al bot, que el chat_id es correcto y el *Registro de alertas*
  de TradingView (muestra si el webhook falló).

## 📊 Nasdaq 100 y Bitcoin: qué los mueve y cómo los lee el indicador

El indicador reconoce el activo por el ticker y aplica su **perfil**:

- **Oro:** XAU, GOLD, GC.
- **Nasdaq:** NQ, MNQ, NAS100, US100, USTEC, NDX.
- **Bitcoin:** BTC, XBT, MBT.

Si tu bróker usa otro nombre, elige el perfil a mano en *⚡ Performance → Asset Profile*. El HUD muestra GOLD, NASDAQ o BITCOIN.

### Qué mueve a cada uno (investigación)

| | Oro | Nasdaq 100 | Bitcoin |
|---|---|---|---|
| Dólar (DXY) | ▲ dólar → ▼ oro | ▲ dólar → ▼ (efecto débil) | ▲ dólar → ▼ BTC (liquidez en dólares) |
| Tasas (2Y / 10Y) | ▲ tasas → ▼ | ▲ tasas → ▼ (activo de larga duración: las tecnológicas descuentan flujos lejanos) | ▲ tasas reales → ▼ |
| Riesgo (VIX y bolsa) | refugio: VIX ▲ → oro ▲ | activo de riesgo: VIX ▲ → ▼ | sigue al Nasdaq: Nasdaq ▲ / VIX ▼ → BTC ▲ |
| Flujo propio | — | — | **Prima de Coinbase**: Coinbase BTC-USD contra Binance BTC-USDT. Si sube, compran los ETF e institucionales de EE. UU. |
| Par SMT | plata | S&P 500 (ES) | Ethereum |
| Horas fuertes (NY) | 08:20 apertura COMEX · 10:00 fix PM LBMA | 08:30 datos · 09:30 apertura al contado · 14:00 FOMC · 15:50 desequilibrio MOC | 13:00–22:00 UTC concentra ≈ 51 % de la varianza diaria (2022-25), con pico a las 15:00 UTC (10:00 NY en invierno) |
| Vencimientos | opciones COMEX | 3er viernes (OpEx mensual) | último viernes (Deribit / CME) |
| Cuándo no operar | fixes LBMA · 16:50–18:05 | 15:50–18:05 (cierre al contado + pausa CME) | fines de semana (CME y ETF cerrados) · *funding* 00/08/16 UTC ±5 min · 16:50–18:05 |

### Qué cambia en el indicador según el perfil

**Factores macro.** Las ponderaciones cambian por activo:

| Perfil | 2Y | Fed | Riesgo | Prima de Coinbase | Mezcla con el DXY |
|---|---|---|---|---|---|
| Oro | 45 % | 15 % | 40 % | — | 60/40 |
| Nasdaq | 40 % | 15 % | 45 % | — | 30/70 |
| Bitcoin | 30 % | 10 % | 35 % (sobre el Nasdaq) | 25 % | 40/60 |

- En Nasdaq y Bitcoin el signo del riesgo se invierte: un VIX en alza los hace bajar.
- La detección de "liquidación" solo se aplica al oro.
- El bono a 10 años se activa solo (*Auto*) en Nasdaq y Bitcoin.
- Cada factor pesa según la correlación en vivo con el activo, así que si la relación se rompe, deja de contar.

**Killzones.** Son iguales en Nasdaq y Bitcoin:

- Londres 02–05.
- NY AM 08:30–11:00.
- NY PM 13:30–16:00.

El oro mantiene 08:20 (apertura COMEX) y 13:30–15:00.

**Horarios y referencias:**

- **Rango de apertura:** de 09:30 a 10:00 en Nasdaq y Bitcoin, de 08:20 a 08:50 en el oro.
- **Apertura diaria de referencia:** el oro y el Nasdaq usan la medianoche de NY (MOP). Bitcoin usa las 00:00 UTC, la vela diaria de las exchanges.
- **Bloqueos:** el fix LBMA solo aplica al oro. Bitcoin bloquea los fines de semana y el *funding*; cada uno se puede desactivar. El Nasdaq bloquea desde las 15:50.
- **Lo que no cambia:** las noticias (NFP, CPI, FOMC, PCE, solicitudes de desempleo) se aplican a los tres, porque los mueven igual.

**Lo que no hace falta ajustar:**

- Todo lo de precio va en múltiplos del ATR: FVG, EQH/EQL, stop, distancia. Las tolerancias "en puntos" son puntos de probabilidad (PoT %), no de precio.
- El auto-aprendizaje calibra cada gráfico por separado.

Horas en Chile (diciembre, NY + 2 h): el Nasdaq abre al contado a las **11:30**, los datos salen a las **10:30**, el FOMC a las **16:00**, y el cierre es a las **18:00**. En Bitcoin la hora más volátil suele ser **12:00–13:00**, y el *funding* cae a las **21:00 · 05:00 · 13:00**.

Fuentes:

- [Forex.com: Nasdaq y rendimientos](https://www.forex.com/en-us/news-and-analysis/nasdaq-100-outlook-bond-yields-stoke-wall-street-risk/)
- [CME: indicadores que más mueven el mercado](https://www.cmegroup.com/insights/economic-research/2025/economic-indicators-that-most-impact-markets.html)
- [CryptoSlate: BTC se mueve en horario de Wall Street](https://cryptoslate.com/crypto-never-closes-but-bitcoin-ethereum-xrp-and-solana-now-move-on-wall-street-time/)
- [Hansen et al., dinámica intradía de BTC](https://arxiv.org/abs/2109.12142v1)
- [CryptoSlate: dólar y BTC](https://cryptoslate.com/does-a-weaker-dollar-drive-bitcoin-price-now/)
- [Yahoo/Schwab: liquidez y BTC](https://finance.yahoo.com/news/liquidity-lifts-bitcoin-halving-cycle-155924518.html)

## 🧩 Lo aprendido de la biblioteca de LuxAlgo

Revisé [luxalgo.com/library](https://www.luxalgo.com/library/), que tiene 855 indicadores, sobre todo las categorías SMC/ICT, Structure, Levels y Time & Sessions. **No copié código de LuxAlgo.** Sus condiciones de uso no permiten copiar ni modificar sus scripts sin permiso por escrito, así que tomé las ideas y las programé desde cero.

**Lo que el indicador ya tenía:**

| Concepto de LuxAlgo | En DOL Engine Pro |
|---|---|
| Smart Money Concepts (BOS/CHoCH, OB, EQH/EQL, FVG, premium/discount) | Motores de 1H y 15m, BOS/MSS y el filtro de premium/discount |
| Buyside & Sellside Liquidity | Niveles de liquidez y DOL |
| Breaker Blocks | Zonas *Breakers* |
| Asia Sweep Reversals / AMD | *Asia Judas* y las barridas de sesión |
| CHoCH Sweep / MSS Sweeps / Displacement Sweep Reversal | Señales tras barrer el DOL, con confirmación de Rechazo, Desplazamiento o MSS |
| Volume Profile (POC, LVN) | Order Flow y perfil de volumen |

**Lo nuevo (grupo 🧩 IFVG · VWAP):**

- **IFVG (FVG invertido)**, idea de *Sweeps & IFVGs*. Después de barrer liquidez, el último FVG de la caída (en una compra) o de la subida (en una venta) que el precio cruza al cerrar se invierte y confirma el giro.
  - Hay dos modos nuevos de confirmación: `Rejection + IFVG` y `Rejection + MSS or IFVG`. El modo por defecto sigue siendo `Rejection + MSS`.
  - La señal dibuja la zona IFVG que la confirmó, y la borra al cerrarse la señal.
- **VWAP de la sesión**, idea de *Multi-Day Volume Profile VWAP* y *Anchored VWAP*. Es una línea fina: el precio justo del día.
  - Se ancla al día de trading (18:00 NY) o a la medianoche de NY.
  - Las bandas ±σ son opcionales.
  - Hay un filtro opcional: comprar solo bajo el VWAP y vender solo sobre él.
  - La etiqueta de la señal muestra `VWAP ✔/✖` y la alerta incluye el VWAP.

## 🧭 Anti-repaint
- La estructura, las zonas y los eventos solo se procesan en velas **cerradas** (`barstate.isconfirmed`).
- Los datos HTF se piden con `[1]` + `lookahead_on`, el patrón estándar sin repintado.
- Solo la puntuación y el PoT se actualizan en vivo.

## 🗺️ Roadmap (siguientes mejoras)
- [ ] Killzones / sesiones (Asia, Londres, NY) como confluencia y como liquidez (máximo y mínimo de sesión).
- [ ] Volume Profile: LVN/HVN y POC por zona (estilo *heatmap*).
- [ ] Detección de *inducement* y barridas (Turtle Soup).
- [ ] OTE (Optimal Trade Entry, Fibonacci 62–79%).
- [ ] SMT divergence entre activos correlacionados.
- [ ] Backtest de tasa de acierto del DOL (para calibrar los pesos y el PoT).


---

## 🤖 Bot para MetaTrader 5 (carpeta `bot-metatrader/`)

El indicador envía sus señales por **webhook** a un pequeño **puente** que corre en tu PC (`puente_dol.py`, Python sin dependencias). El EA **`DOL_Bot.mq5`** las lee cada segundo y opera en MT5:

- **COMPRA / VENTA:** abre con SL y TP.
- **TP:** lo mueve cuando cambia el DOL.
- **Cierre:** cierra la posición si el DOL se invalida.

Tiene sus propias reglas de riesgo: % de riesgo por operación, máximo de operaciones y de pérdida por día, filtro de spread, no persigue el precio y **solo opera en DEMO** si no lo cambias.

Guía paso a paso: [`bot-metatrader/README.md`](./bot-metatrader/README.md).

---

## 🔌 MetaTrader MCP Server (carpeta `metatrader-mcp-server/`)

Copia del proyecto open source [ariadng/metatrader-mcp-server](https://github.com/ariadng/metatrader-mcp-server) (licencia MIT, commit `bd2ff59`). Es un **puente entre Claude y MetaTrader 5**: deja ver la cuenta, las posiciones, los precios y el historial desde Claude.

### Cambios en esta copia
- 🔒 **Modo solo lectura por defecto.** Claude solo ve 13 herramientas de lectura: cuenta, posiciones, órdenes pendientes, precios, velas e historial. Las 12 que abren, modifican, cierran o cancelan órdenes se activan solo con `--allow-trading` (o `MT5_READ_ONLY=false`).
- 🛠 **`mcp[cli]>=1.6.0,<2`**: el original no limitaba la versión, y con `mcp` 2.x (donde `FastMCP` cambió de nombre) el servidor no arranca.
- No se incluyeron `build/` ni `dist/` (archivos compilados), ni el enlace `.claude/skills`, que activaba un skill que ejecuta órdenes **sin pedir confirmación**. El texto sigue en `claude-skill/trading/SKILL.md`.

### Instalación en Windows (para ver tu cuenta desde Claude Desktop)
**Necesitas:** PC con **Windows**, **MetaTrader 5** con tu cuenta abierta, **Python 3.10+** (al instalar, marca *Add Python to PATH*) y la app **Claude Desktop**.

1. **Descarga este repositorio:** en GitHub, *Code → Download ZIP*, y descomprímelo, por ejemplo en `C:\Trading\Mejora-Trading-DOl`.
2. **Instala el servidor desde esta carpeta.** Hazlo así y no con `pip install metatrader-mcp-server`, porque esa es la versión original, sin modo solo lectura. Abre *Símbolo del sistema* y ejecuta:
   ```
   pip install "C:\Trading\Mejora-Trading-DOl\metatrader-mcp-server"
   ```
3. **Usa tu contraseña de inversor** (*investor password*). Es la contraseña de **solo lectura** de MT5: con ella la cuenta **no puede operar**, aunque algo falle. La encuentras en MT5, en *Archivo → Abrir cuenta / Cambiar contraseña*, o en el correo de tu bróker.
4. **Configura Claude Desktop.** Abre `%APPDATA%\Claude\claude_desktop_config.json` y pon:
   ```json
   {
     "mcpServers": {
       "metatrader": {
         "command": "metatrader-mcp-server",
         "args": [
           "--login",     "TU_NUMERO_DE_CUENTA",
           "--password",  "TU_CONTRASEÑA_DE_INVERSOR",
           "--server",    "NOMBRE_DEL_SERVIDOR",
           "--transport", "stdio"
         ]
       }
     }
   }
   ```
   El número de cuenta y el servidor aparecen en MT5, en *Archivo → Iniciar sesión en cuenta de trading*. Este archivo queda **solo en tu PC**: nunca lo subas a GitHub.
5. **Reinicia Claude Desktop** y pregunta: *"Muéstrame mi cuenta y mis posiciones abiertas"*.

⚠️ No agregues `--allow-trading` salvo que realmente quieras que Claude pueda operar, y en ese caso prueba primero en una **cuenta demo**.


---

## 💼 Capital.com → Claude (carpeta `capital-mcp/`)
Conector **de solo lectura** para ver tu cuenta de **Capital.com** desde Claude Desktop (saldo, posiciones, órdenes, historial y precios) usando la API oficial de Capital.com. **No necesita MetaTrader 5 ni Windows**: funciona en cualquier computadora con Claude Desktop. Instrucciones en [`capital-mcp/README.md`](./capital-mcp/README.md).

## Skills de day trading instaladas (`.claude/skills/trader-*`)

Copiadas de [Jakeschincariol/day-trader-skill](https://github.com/Jakeschincariol/day-trader-skill)
(commit `3d0f4ef`, licencia MIT en `.claude/skills/DAY_TRADER_LICENSE`). Son 11 skills
(`/trader-scanner`, `/trader-news`, `/trader-entry`, `/trader-exit`, `/trader-timemachine`,
`/trader-risk`, `/trader-budget`, `/trader-broker`, `/trader-alerts`, `/trader-analyst`,
`/trader-pelosi`) pensadas para **acciones de EE. UU.** (Yahoo, 9:30–16:00 NY). Ninguna
envía órdenes sola; `trader-broker` necesita un conector de bróker que aquí no está configurado.

Para oro la más útil es la **Time Machine**. Cambio local: `timemachine.py` acepta símbolos
de futuros como `GC=F` (el oro de COMEX en Yahoo; `XAUUSD=X` no existe allí).

Como el oro se mueve sobre todo fuera de 9:30–16:00 (Asia, Londres), hay una versión de 24 h:
`herramientas/gold_timemachine_24h.py`. Usa el mismo método (velas de 5m de la misma hora,
60 días, seed 19), cubre la sesión completa de COMEX y simula una orden límite
(llenado → cancelada si llega a TP1 antes → SL a entrada tras TP1). Los niveles van en spot
y se convierten con `--base` (futuro − spot, ~+25 en dic-2026).

```bash
python3 herramientas/gold_timemachine_24h.py --side sell --entry 3628 --sl 3658 \
    --tp1 3587.5 --tp2 3557 --base 25.3 --start "2026-12-01 12:45" --hours 23.25
```

Es una simulación con la volatilidad reciente, no una predicción, y no sabe de FVG/OB.
