import uuid
from flask import Flask, render_template, request, jsonify, session
from engine.pipeline import run_pipeline
from engine.plotter import plot_unified, figure_to_json
from services.replay import replay_state
from services.paper import paper_book
from services.scanner import scanner_cache

ALL_TICKERS = [
    "WIPRO.NS","TATASTEEL.NS","JIOFIN.NS","ONGC.NS","POWERGRID.NS","ITC.NS",
    "NTPC.NS","KOTAKBANK.NS","BEL.NS","COALINDIA.NS","HDFCLIFE.NS","HDFCBANK.NS",
    "BAJFINANCE.NS","SHRIRAMFIN.NS","SBIN.NS","HINDALCO.NS","HCLTECH.NS","INFY.NS",
    "TATACONSUM.NS","JSWSTEEL.NS","ICICIBANK.NS","AXISBANK.NS","DRREDDY.NS",
    "RELIANCE.NS","CIPLA.NS","NESTLEIND.NS","TECHM.NS","ADANIPORTS.NS",
    "BAJAJFINSV.NS","SUNPHARMA.NS","BHARTIARTL.NS","SBILIFE.NS",
]
TIMEFRAMES = ["1m","5m","15m","1h","1d"]

app = Flask(__name__)
app.secret_key = "change-me"

def sid():
    if "sid" not in session:
        session["sid"] = str(uuid.uuid4())
    return session["sid"]

@app.route("/")
def index():
    return render_template("chart.html",
                           tickers=ALL_TICKERS, timeframes=TIMEFRAMES)

@app.route("/scanner")
def scanner_page():
    return render_template("scanner.html",
                           tickers=ALL_TICKERS, timeframes=TIMEFRAMES)

# ---------- CHART ----------
@app.route("/api/chart")
def api_chart():
    ticker = request.args.get("ticker", ALL_TICKERS[0])
    tf     = request.args.get("timeframe", "1m")
    res, err = run_pipeline(ticker, tf)
    if err: return jsonify({"ok": False, "msg": err})
    df  = res["df"]
    fig = plot_unified(df, res["most_frequent_range"],
                       res["collapse_threshold"], res["flickers"],
                       title=f"{ticker} — {tf}")
    return jsonify({"ok": True, "fig": figure_to_json(fig),
                    "last_price": float(df.iloc[-1]["close"]),
                    "decision": df.iloc[-1]["decision"]})

# ---------- REPLAY ----------
@app.route("/api/replay/load", methods=["POST"])
def replay_load():
    p = request.json
    res, err = run_pipeline(p["ticker"], p.get("timeframe","1m"))
    if err: return jsonify({"ok": False, "msg": err})
    replay_state.load(sid(), res["df"])
    return jsonify({"ok": True, "n_bars": len(res["df"])})

@app.route("/api/replay/<action>", methods=["POST"])
def replay_action(action):
    if action == "play":  replay_state.play(sid())
    elif action == "stop": replay_state.stop(sid())
    elif action == "reset": replay_state.reset(sid())
    elif action == "speed":
        replay_state.set_speed(sid(), request.json.get("speed", 1.0))
    return jsonify({"ok": True})

@app.route("/api/replay/frame")
def replay_frame():
    df = replay_state.step(sid())
    if df is None or len(df) < 30:
        return jsonify({"ok": False, "msg": "no data"})
    # Re-build the figure on a slice (cheap because the heavy compute already happened)
    from engine.wedge import rolling_wedge_volume, WINDOW
    fig = plot_unified(df, df['cand_range'].round(4).value_counts().idxmax(),
                       df['wedge_volume'].quantile(0.15),
                       int((df['hmm_state'].diff().abs() > 0).sum()),
                       title="Replay")
    return jsonify({"ok": True, "fig": figure_to_json(fig),
                    "last_price": float(df.iloc[-1]["close"])})

# ---------- PAPER TRADING ----------
@app.route("/api/paper/trade", methods=["POST"])
def paper_trade():
    p = request.json
    return jsonify(paper_book.trade(sid(), p["ticker"], p["side"],
                                    p["qty"], p["price"]))

@app.route("/api/paper/book")
def paper_get():
    return jsonify({"ok": True, "book": paper_book.get(sid())})

@app.route("/api/paper/reset", methods=["POST"])
def paper_reset():
    return jsonify({"ok": True, "book": paper_book.reset(sid())})

# ---------- SCANNER ----------
@app.route("/api/scan")
def api_scan():
    tf = request.args.get("timeframe", "1m")
    rows = scanner_cache.scan(ALL_TICKERS, tf)
    return jsonify({"ok": True, "rows": rows})

@app.route("/api/scan/reset", methods=["POST"])
def api_scan_reset():
    scanner_cache.reset()
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=True, port=5000)