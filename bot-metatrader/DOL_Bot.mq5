//+------------------------------------------------------------------+
//| DOL_Bot.mq5 · Bot de MetaTrader 5 conectado a DOL Engine Pro      |
//| TradingView (alerta webhook) → puente_dol.py → este EA            |
//|                                                                  |
//| Lee las señales del puente cada segundo y:                        |
//|   · entry   → abre COMPRA / VENTA con SL y TP del indicador       |
//|   · tp_move → mueve el TP cuando el DOL cambia                    |
//|   · close   → cierra si el DOL se invalidó (o tocó TP / SL)       |
//|   · test    → solo lo escribe en el registro                      |
//| Riesgo: % del balance por operación, máx. operaciones por día,    |
//| pérdida diaria máxima, spread y desfase de precio. Solo DEMO por  |
//| defecto. Educativo: no es asesoría financiera.                    |
//+------------------------------------------------------------------+
#property copyright "DOL Engine Pro"
#property version   "1.00"
#property description "Opera las señales de DOL Engine Pro (TradingView) recibidas por el puente webhook."
#include <Trade\Trade.mqh>

input group "Conexión con el puente"
input string InpBridgeUrl   = "http://127.0.0.1:8080"; // URL del puente (agrégala en Herramientas → Opciones → Asesores Expertos)
input string InpBridgeKey   = "";                      // Clave (la misma del indicador y del puente)
input int    InpPollMs      = 1000;                    // Consultar cada (ms)

input group "Símbolo"
input string InpSymbol      = "";       // Símbolo del bróker (vacío = el del gráfico). Ej: XAUUSD, GOLD, US100, BTCUSD
input string InpTvSymbols   = "";       // Tickers de TradingView aceptados, separados por coma (vacío = cualquiera)

input group "Riesgo"
input double InpRiskPct     = 0.5;      // Riesgo por operación (% del balance)
input double InpMaxLots     = 1.0;      // Lote máximo
input int    InpMaxTradesDay = 3;       // Máx. operaciones por día
input double InpMaxDayLossPct = 2.0;    // Pérdida diaria máxima (% del balance al iniciar el día)
input int    InpMaxPositions = 1;       // Máx. posiciones abiertas del bot a la vez
input double InpMaxSpreadSL = 0.15;     // Spread máximo (fracción de la distancia al SL)
input double InpMaxGapR     = 0.30;     // Desfase máx. entre precio del bróker y entrada de la señal (en R)
input int    InpMaxAgeSec   = 60;       // Ignorar señales con más de N segundos
input int    InpSlippagePts = 30;       // Deslizamiento máximo (puntos)

input group "Gestión"
input bool   InpAllowBuy    = true;     // Permitir compras
input bool   InpAllowSell   = true;     // Permitir ventas
input bool   InpFollowTp    = true;     // Mover el TP cuando el DOL cambia (tp_move)
input bool   InpCloseOnExit = true;     // Cerrar cuando el indicador cierra la señal (DOL invalidado, TP o SL)
input bool   InpAllowReal   = false;    // ⚠ Permitir cuenta REAL (por defecto solo DEMO)
input long   InpMagic       = 260312;   // Número mágico

CTrade   trade;
string   gSym;
long     gLastSeq = -1;
string   gSeqVar;
string   gBootVar;
datetime gDayStart = 0;
double   gDayBalance = 0.0;

//+------------------------------------------------------------------+
int OnInit()
{
   gSym = (InpSymbol == "") ? _Symbol : InpSymbol;
   if(!SymbolSelect(gSym, true))
   {
      Print("DOL_Bot: el símbolo ", gSym, " no existe en este bróker. Revisa 'Símbolo del bróker'.");
      return INIT_PARAMETERS_INCORRECT;
   }
   if(StringLen(InpBridgeKey) < 16)
   {
      Print("DOL_Bot: pon la clave del puente (mínimo 16 caracteres).");
      return INIT_PARAMETERS_INCORRECT;
   }
   bool demo = AccountInfoInteger(ACCOUNT_TRADE_MODE) == ACCOUNT_TRADE_MODE_DEMO;
   if(!demo && !InpAllowReal)
   {
      Print("DOL_Bot: esta es una cuenta REAL y 'Permitir cuenta REAL' está apagado. El bot no opera. Pruébalo primero en DEMO.");
      return INIT_FAILED;
   }
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(InpSlippagePts);
   trade.SetTypeFillingBySymbol(gSym);
   gSeqVar  = "DOLBOT_SEQ_" + IntegerToString(InpMagic);
   gBootVar = "DOLBOT_BOOT_" + IntegerToString(InpMagic);
   if(GlobalVariableCheck(gSeqVar))
      gLastSeq = (long)GlobalVariableGet(gSeqVar);
   EventSetMillisecondTimer(MathMax(250, InpPollMs));
   PrintFormat("DOL_Bot listo · %s · cuenta %s · riesgo %.2f%% · puente %s",
               gSym, demo ? "DEMO" : "REAL", InpRiskPct, InpBridgeUrl);
   return INIT_SUCCEEDED;
}

void OnDeinit(const int reason)
{
   EventKillTimer();
}

//+------------------------------------------------------------------+
//| Consulta al puente                                               |
//+------------------------------------------------------------------+
void OnTimer()
{
   string url = InpBridgeUrl + "/signals?after=" + IntegerToString(gLastSeq > 0 ? gLastSeq : 0) + "&key=" + InpBridgeKey;
   char   post[], res[];
   string hdrs;
   ResetLastError();
   int code = WebRequest("GET", url, "", 3000, post, res, hdrs);
   if(code == -1)
   {
      static datetime warned = 0;
      if(TimeCurrent() - warned > 300)
      {
         PrintFormat("DOL_Bot: no llego al puente (error %d). ¿Está abierto puente_dol.py y la URL %s está en "
                     "Herramientas → Opciones → Asesores Expertos → Permitir WebRequest?", GetLastError(), InpBridgeUrl);
         warned = TimeCurrent();
      }
      return;
   }
   if(code != 200)
   {
      PrintFormat("DOL_Bot: el puente respondió %d (¿clave distinta?)", code);
      return;
   }
   string body = CharArrayToString(res, 0, WHOLE_ARRAY, CP_UTF8);
   string lines[];
   int n = StringSplit(body, '\n', lines);
   if(n < 1)
      return;
   string head[];
   if(StringSplit(lines[0], '|', head) < 4 || head[0] != "last")
      return;
   long lastSeq   = StringToInteger(head[1]);
   long bridgeNow = StringToInteger(head[2]);
   long boot      = StringToInteger(head[3]);
   // primera vez, o el puente se reinició: no ejecutar señales viejas
   bool sameBoot = GlobalVariableCheck(gBootVar) && (long)GlobalVariableGet(gBootVar) == boot;
   if(gLastSeq < 0 || !sameBoot || lastSeq < gLastSeq)
   {
      GlobalVariableSet(gBootVar, (double)boot);
      SaveSeq(lastSeq);
      PrintFormat("DOL_Bot: conectado al puente · empieza desde la señal #%I64d", lastSeq);
      return;
   }
   for(int i = 1; i < n; i++)
   {
      string f[];
      if(StringSplit(lines[i], '|', f) < 10)
         continue;
      long seq = StringToInteger(f[0]);
      if(seq <= gLastSeq)
         continue;
      Handle(seq, StringToInteger(f[1]), bridgeNow, f[2], f[3], f[4],
             StringToDouble(f[5]), StringToDouble(f[6]), StringToDouble(f[7]), f[8], f[9]);
      SaveSeq(seq);
   }
}

void SaveSeq(long seq)
{
   gLastSeq = seq;
   GlobalVariableSet(gSeqVar, (double)seq);
}

//+------------------------------------------------------------------+
bool TvSymbolOk(string tv)
{
   if(InpTvSymbols == "")
      return true;
   string parts[];
   int k = StringSplit(InpTvSymbols, ',', parts);
   for(int i = 0; i < k; i++)
   {
      string p = parts[i];
      StringTrimLeft(p);
      StringTrimRight(p);
      if(StringCompare(p, tv, false) == 0)
         return true;
   }
   return false;
}

void Handle(long seq, long recv, long now, string ev, string side, string tvSym,
            double entry, double sl, double tp, string id, string why)
{
   PrintFormat("DOL_Bot #%I64d %s %s %s entrada %.5f SL %.5f TP %.5f id %s %s", seq, ev, side, tvSym, entry, sl, tp, id, why);
   if(ev == "test")
   {
      Print("DOL_Bot: ✔ PRUEBA recibida. TradingView → puente → MT5 funciona.");
      return;
   }
   if(!TvSymbolOk(tvSym))
   {
      Print("DOL_Bot: ignorada, el ticker ", tvSym, " no está en 'Tickers de TradingView aceptados'.");
      return;
   }
   if(ev == "entry")
   {
      if(now - recv > InpMaxAgeSec)
      {
         PrintFormat("DOL_Bot: entrada ignorada, llegó hace %I64d s (máx. %d).", now - recv, InpMaxAgeSec);
         return;
      }
      OpenTrade(side, entry, sl, tp, id);
   }
   else if(ev == "tp_move" && InpFollowTp)
      MoveTp(id, entry, tp);
   else if(ev == "close" && InpCloseOnExit)
      CloseById(id, why);
}

//+------------------------------------------------------------------+
//| Reglas de riesgo del día                                         |
//+------------------------------------------------------------------+
void DayStats(int &trades, double &pnl)
{
   MqlDateTime t;
   TimeToStruct(TimeCurrent(), t);
   t.hour = 0;
   t.min = 0;
   t.sec = 0;
   datetime day = StructToTime(t);
   if(day != gDayStart)
   {
      gDayStart = day;
      gDayBalance = AccountInfoDouble(ACCOUNT_BALANCE);
   }
   trades = 0;
   pnl = 0.0;
   if(!HistorySelect(day, TimeCurrent() + 60))
      return;
   int deals = HistoryDealsTotal();
   for(int i = 0; i < deals; i++)
   {
      ulong tk = HistoryDealGetTicket(i);
      if(HistoryDealGetInteger(tk, DEAL_MAGIC) != InpMagic)
         continue;
      long entryType = HistoryDealGetInteger(tk, DEAL_ENTRY);
      if(entryType == DEAL_ENTRY_IN)
         trades++;
      pnl += HistoryDealGetDouble(tk, DEAL_PROFIT) + HistoryDealGetDouble(tk, DEAL_SWAP) + HistoryDealGetDouble(tk, DEAL_COMMISSION);
   }
   // posiciones abiertas del bot (flotante)
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong pt = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == InpMagic)
         pnl += PositionGetDouble(POSITION_PROFIT) + PositionGetDouble(POSITION_SWAP);
   }
}

int BotPositions()
{
   int k = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong pt = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == InpMagic)
         k++;
   }
   return k;
}

bool HasId(string id)
{
   string tag = "DOL " + id;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong pt = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) == InpMagic && PositionGetString(POSITION_COMMENT) == tag)
         return true;
   }
   return false;
}

//+------------------------------------------------------------------+
//| Abrir                                                            |
//+------------------------------------------------------------------+
void OpenTrade(string side, double sEntry, double sSl, double sTp, string id)
{
   bool buy = side == "buy";
   if((buy && !InpAllowBuy) || (!buy && !InpAllowSell))
   {
      Print("DOL_Bot: ", buy ? "compras" : "ventas", " desactivadas.");
      return;
   }
   if(HasId(id))
      return;
   int trades;
   double pnl;
   DayStats(trades, pnl);
   if(trades >= InpMaxTradesDay)
   {
      PrintFormat("DOL_Bot: no opera, ya hizo %d operaciones hoy (máx. %d).", trades, InpMaxTradesDay);
      return;
   }
   if(gDayBalance > 0 && pnl <= -InpMaxDayLossPct / 100.0 * gDayBalance)
   {
      PrintFormat("DOL_Bot: no opera, pérdida del día %.2f llegó al límite de %.1f%%.", pnl, InpMaxDayLossPct);
      return;
   }
   if(BotPositions() >= InpMaxPositions)
   {
      Print("DOL_Bot: no opera, ya hay ", InpMaxPositions, " posición(es) abiertas del bot.");
      return;
   }
   if(!(bool)SymbolInfoInteger(gSym, SYMBOL_TRADE_MODE) || !TerminalInfoInteger(TERMINAL_TRADE_ALLOWED))
   {
      Print("DOL_Bot: el trading está desactivado (botón Algo Trading o mercado cerrado).");
      return;
   }
   MqlTick tk;
   if(!SymbolInfoTick(gSym, tk))
      return;
   double dist = MathAbs(sEntry - sSl);      // riesgo de la señal (1R)
   double tpD  = MathAbs(sTp - sEntry);
   if(dist <= 0 || tpD <= 0)
      return;
   double price  = buy ? tk.ask : tk.bid;
   double spread = tk.ask - tk.bid;
   if(spread > InpMaxSpreadSL * dist)
   {
      PrintFormat("DOL_Bot: spread %.5f demasiado alto frente al SL (%.5f).", spread, dist);
      return;
   }
   // desfase: el precio del bróker no debe estar lejos de la entrada de la señal
   double gap = buy ? price - sEntry : sEntry - price;   // positivo = peor precio
   if(gap > InpMaxGapR * dist)
   {
      PrintFormat("DOL_Bot: el precio ya se alejó %.2fR de la entrada de la señal. No persigue.", gap / dist);
      return;
   }
   int    dg    = (int)SymbolInfoInteger(gSym, SYMBOL_DIGITS);
   double pt    = SymbolInfoDouble(gSym, SYMBOL_POINT);
   double stopL = (double)SymbolInfoInteger(gSym, SYMBOL_TRADE_STOPS_LEVEL) * pt;
   // mismas distancias que la señal, aplicadas al precio del bróker
   double slP = NormalizeDouble(buy ? price - dist : price + dist, dg);
   double tpP = NormalizeDouble(buy ? price + tpD : price - tpD, dg);
   if(dist < stopL || tpD < stopL)
   {
      Print("DOL_Bot: SL / TP más cerca que el mínimo del bróker.");
      return;
   }
   // lote por riesgo
   double loss1;
   if(!OrderCalcProfit(buy ? ORDER_TYPE_BUY : ORDER_TYPE_SELL, gSym, 1.0, price, slP, loss1) || loss1 >= 0)
   {
      Print("DOL_Bot: no pude calcular el riesgo por lote.");
      return;
   }
   double riskMoney = AccountInfoDouble(ACCOUNT_BALANCE) * InpRiskPct / 100.0;
   double step = SymbolInfoDouble(gSym, SYMBOL_VOLUME_STEP);
   double vmin = SymbolInfoDouble(gSym, SYMBOL_VOLUME_MIN);
   double vmax = MathMin(SymbolInfoDouble(gSym, SYMBOL_VOLUME_MAX), InpMaxLots);
   double lots = MathFloor(riskMoney / MathAbs(loss1) / step) * step;
   lots = MathMin(lots, vmax);
   if(lots < vmin)
   {
      PrintFormat("DOL_Bot: el lote mínimo (%.2f) arriesga más que %.2f%% del balance. No opera.", vmin, InpRiskPct);
      return;
   }
   lots = NormalizeDouble(lots, 2);
   string cmt = "DOL " + id;
   bool ok = buy ? trade.Buy(lots, gSym, 0.0, slP, tpP, cmt) : trade.Sell(lots, gSym, 0.0, slP, tpP, cmt);
   if(ok && (trade.ResultRetcode() == TRADE_RETCODE_DONE || trade.ResultRetcode() == TRADE_RETCODE_PLACED))
      PrintFormat("DOL_Bot: ✔ %s %.2f lotes %s · SL %.5f · TP %.5f · riesgo %.2f",
                  buy ? "COMPRA" : "VENTA", lots, gSym, slP, tpP, riskMoney);
   else
      PrintFormat("DOL_Bot: ✖ orden rechazada: %d %s", trade.ResultRetcode(), trade.ResultRetcodeDescription());
}

//+------------------------------------------------------------------+
//| Mover TP / cerrar                                                |
//+------------------------------------------------------------------+
void MoveTp(string id, double sEntry, double sTp)
{
   string tag = "DOL " + id;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong pt = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic || PositionGetString(POSITION_COMMENT) != tag)
         continue;
      bool   buy  = PositionGetInteger(POSITION_TYPE) == POSITION_TYPE_BUY;
      double open = PositionGetDouble(POSITION_PRICE_OPEN);
      double tpD  = sTp - sEntry;                       // misma distancia que en TradingView
      if((buy && tpD <= 0) || (!buy && tpD >= 0))
         continue;
      int    dg  = (int)SymbolInfoInteger(PositionGetString(POSITION_SYMBOL), SYMBOL_DIGITS);
      double ntp = NormalizeDouble(open + tpD, dg);
      if(trade.PositionModify(pt, PositionGetDouble(POSITION_SL), ntp))
         PrintFormat("DOL_Bot: TP movido al nuevo DOL → %.5f", ntp);
   }
}

void CloseById(string id, string why)
{
   string tag = "DOL " + id;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
   {
      ulong pt = PositionGetTicket(i);
      if(PositionGetInteger(POSITION_MAGIC) != InpMagic || PositionGetString(POSITION_COMMENT) != tag)
         continue;
      if(trade.PositionClose(pt))
         PrintFormat("DOL_Bot: posición %s cerrada (%s).", id, why == "invalid" ? "el DOL se invalidó" : why);
   }
}
//+------------------------------------------------------------------+
