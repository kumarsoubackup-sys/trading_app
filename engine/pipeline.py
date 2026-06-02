import numpy as np
from .data import fetch_intraday
from .indicator import HilegaMilegaHybridVolume
from .features import engineer_features, add_indicator_derived_features
from .wedge import rolling_wedge_volume, WINDOW
from .hmm_regime import fit_hmm

FEATURES = [
    'ret','range','body','upper_wick','lower_wick',
    'signed_flow','vol_z','micro_mom',
    'hp_ht_spread','pade_slope','conf_flow','rsi_dev',
]

def run_pipeline(ticker, timeframe="1m", start_str=None, end_str=None):
    df = fetch_intraday(ticker, timeframe, start_str, end_str)
    if len(df) < 60:
        return None, f"Need ≥60 bars, got {len(df)}"

    indicator = HilegaMilegaHybridVolume(
        rsi_len=9, angle_length=5, length=30,
        w_twma=0.4, w_vwap=0.6, w_ewma=0.4,
        use_session=True, use_alpha=True, alpha_input=0.1,
    )
    df = engineer_features(df)
    df = indicator.calculate(df)
    df = add_indicator_derived_features(df)
    df = df.dropna(subset=['ret','range','body','hybridPrice','pade']).copy()

    df['wedge_volume']   = rolling_wedge_volume(df[FEATURES], window=WINDOW)
    collapse_threshold   = df['wedge_volume'].quantile(0.15)
    df['wedge_collapse'] = df['wedge_volume'] < collapse_threshold

    df, flickers = fit_hmm(df)

    df['triple_sell'] = df['wedge_collapse'] & (df['hmm_crisis']==1) & \
                        df['decision'].isin(['⬇️ SELL','⬇️ STRONG SELL'])
    df['triple_buy']  = (~df['wedge_collapse']) & (df['hmm_crisis']==0) & \
                        df['decision'].isin(['⬆️ BUY','⬆️ STRONG BUY'])

    df['cand_range'] = df['high'] - df['low']
    mfr = df['cand_range'].round(4).value_counts().idxmax()

    return {
        "df": df,
        "flickers": flickers,
        "collapse_threshold": collapse_threshold,
        "most_frequent_range": mfr,
    }, None