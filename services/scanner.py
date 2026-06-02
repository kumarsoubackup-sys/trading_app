import time, threading
from engine.pipeline import run_pipeline

class ScannerCache:
    def __init__(self, ttl=60):
        self.ttl = ttl
        self.lock = threading.Lock()
        self.cache = {"ts": 0, "rows": []}

    def scan(self, tickers, timeframe="1m"):
        with self.lock:
            if time.time() - self.cache["ts"] < self.ttl and self.cache["rows"]:
                return self.cache["rows"]
            rows = []
            for t in tickers:
                try:
                    res, err = run_pipeline(t, timeframe)
                    if err: continue
                    df = res["df"]
                    last = df.iloc[-1]
                    rows.append({
                        "ticker": t,
                        "time": str(df.index[-1]),
                        "close": float(last["close"]),
                        "decision": last["decision"],
                        "confidence": float(last["confidence"]),
                        "hmm": last["hmm_label"],
                        "triple_buy_n": int(df["triple_buy"].sum()),
                        "triple_sell_n": int(df["triple_sell"].sum()),
                    })
                except Exception:
                    continue
            self.cache = {"ts": time.time(), "rows": rows}
            return rows

    def reset(self):
        with self.lock:
            self.cache = {"ts": 0, "rows": []}

scanner_cache = ScannerCache(ttl=60)