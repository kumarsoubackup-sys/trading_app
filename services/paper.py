import threading, datetime as dt

class PaperBook:
    def __init__(self, starting_cash=1_000_000):
        self.lock = threading.Lock()
        self.books = {}   # session_id -> {cash, positions{ticker: {qty, avg}}, trades[]}
        self.start = starting_cash

    def _book(self, sid):
        if sid not in self.books:
            self.books[sid] = {"cash": self.start, "positions": {}, "trades": []}
        return self.books[sid]

    def trade(self, sid, ticker, side, qty, price):
        with self.lock:
            b = self._book(sid)
            qty = int(qty); price = float(price)
            cost = qty * price
            if side == "BUY":
                if cost > b["cash"]: return {"ok": False, "msg": "Insufficient cash"}
                b["cash"] -= cost
                pos = b["positions"].get(ticker, {"qty": 0, "avg": 0.0})
                new_qty = pos["qty"] + qty
                pos["avg"] = (pos["avg"]*pos["qty"] + cost) / new_qty if new_qty else 0
                pos["qty"] = new_qty
                b["positions"][ticker] = pos
            else:  # SELL
                pos = b["positions"].get(ticker, {"qty": 0, "avg": 0.0})
                if pos["qty"] < qty: return {"ok": False, "msg": "Insufficient qty"}
                b["cash"] += cost
                pos["qty"] -= qty
                if pos["qty"] == 0: pos["avg"] = 0
                b["positions"][ticker] = pos
            b["trades"].append({
                "time": dt.datetime.now().isoformat(timespec="seconds"),
                "ticker": ticker, "side": side, "qty": qty, "price": price
            })
            return {"ok": True, "book": b}

    def reset(self, sid):
        with self.lock:
            self.books[sid] = {"cash": self.start, "positions": {}, "trades": []}
            return self.books[sid]

    def get(self, sid):
        with self.lock:
            return self._book(sid)

paper_book = PaperBook()