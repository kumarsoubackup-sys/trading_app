import pandas as pd
import yfinance as yf

TIMEFRAME_MAP = {
    "1m":  {"interval": "1m",  "period": "1d"},
    "5m":  {"interval": "5m",  "period": "5d"},
    "15m": {"interval": "15m", "period": "1mo"},
    "1h":  {"interval": "60m", "period": "3mo"},
    "1d":  {"interval": "1d",  "period": "1y"},
}

def fetch_intraday(ticker, timeframe="1m", start_str=None, end_str=None):
    cfg = TIMEFRAME_MAP.get(timeframe, TIMEFRAME_MAP["1m"])
    df_raw = yf.download(ticker, period=cfg["period"], interval=cfg["interval"],
                         progress=False, auto_adjust=False)
    df = df_raw.copy().reset_index()
    df.columns = [str(c[0]).lower() if isinstance(c, tuple) else str(c).lower()
                  for c in df.columns]
    time_col = 'datetime' if 'datetime' in df.columns else 'date'
    df = df[[time_col, 'open', 'high', 'low', 'close', 'volume']] \
            .rename(columns={time_col: 'datetime'})
    dt = pd.to_datetime(df['datetime'])
    if dt.dt.tz is None:
        dt = dt.dt.tz_localize("UTC", nonexistent="shift_forward", ambiguous="NaT")
    df['datetime'] = dt.dt.tz_convert('Asia/Kolkata')
    df = df.set_index('datetime').sort_index().dropna()

    if start_str and end_str:
        s = pd.to_datetime(start_str).tz_localize('Asia/Kolkata')
        e = pd.to_datetime(end_str).tz_localize('Asia/Kolkata')
        df = df[(df.index >= s) & (df.index <= e)].copy()
    return df