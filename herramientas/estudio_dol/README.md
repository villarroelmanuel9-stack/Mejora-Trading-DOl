# Estudio: ¿qué DOL se tocan "sí o sí"?

Base del modo **Sí o sí** de DOL Engine Pro. Mide, con velas reales de 1 minuto, qué % de los niveles de liquidez
se toca dentro de 2 y 4 horas según la distancia (× ATR de 15m), el sesgo de 15m / 1H / 4H, la killzone, el tipo de
nivel, el impulso y las barridas previas.

```
python descargar.py          # ~4 semanas de GC=F, NQ=F y BTC-USD (1 minuto, Yahoo)
python estudio.py .          # genera cands.csv (un caso por nivel y momento, cada 5 minutos)
python tabla.py cands.csv    # tabla principal: cuando el DOL aparece, ¿se toca en 4 / 8 h?
python bt_race.py            # entrar cuando aparece el DOL 'Sí o sí' (TP = DOL, varios tamaños de SL)
python bt_cont.py            # entrada a favor del DOL tras barrer el último swing de 1m
python bt_rev.py             # señal de giro tras tocar el DOL (la del indicador)
```

Resultado de las señales (mismas 4 semanas): **entrar hacia el DOL no tiene ventaja** (≈ 0 R por operación con
TP = DOL; la entrada tras barrer el swing de 1m dio −0,08 R). **El giro tras tocar un DOL** dio +0,37 R por operación
(44 % ganadoras, n 36, igual en las dos mitades), positivo en BTC y oro y negativo en Nasdaq: muestra chica.

Resultado (9 nov – 7 dic 2026): a 0,5–0,75 ATR con las 3 temporalidades a favor se tocó el **86 %** (oro 88, Nasdaq 86,
BTC 85; estable en las dos mitades del período). Más lejos baja rápido: 79 % hasta 1 ATR, 65 % hasta 1,5 ATR.
Detalle y conclusiones en el README principal. Son datos de futuros (Yahoo); en CFD (OANDA, Capital.com) la forma
del resultado es la misma, pero mide tu propio gráfico con la fila `DOL tocados` del HUD.
