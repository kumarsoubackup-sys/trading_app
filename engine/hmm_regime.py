import numpy as np
from hmmlearn.hmm import GaussianHMM

def fit_hmm(df, feat_cols=('ret', 'range', 'signed_flow', 'rsi_dev')):
    X = df[list(feat_cols)].values
    hmm = GaussianHMM(n_components=3, covariance_type='full',
                      n_iter=300, random_state=42)
    hmm.fit(X)
    states = hmm.predict(X)
    probs  = hmm.predict_proba(X)
    state_var = [X[states == s, 0].var() for s in range(3)]
    order = np.argsort(state_var)
    label_map = {order[0]: 'calm', order[1]: 'transition', order[2]: 'crisis'}
    crisis = order[2]

    df = df.copy()
    df['hmm_state']       = states
    df['hmm_label']       = [label_map[s] for s in states]
    df['hmm_crisis']      = (states == crisis).astype(int)
    df['hmm_crisis_prob'] = probs[:, crisis]
    return df, int((df['hmm_state'].diff().abs() > 0).sum())