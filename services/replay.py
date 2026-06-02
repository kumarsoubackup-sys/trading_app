import threading

class ReplayState:
    def __init__(self):
        self.lock = threading.Lock()
        self.sessions = {}   # session_id -> {df, idx, playing, speed}

    def load(self, sid, df):
        with self.lock:
            self.sessions[sid] = {"df": df, "idx": 30, "playing": False, "speed": 1.0}

    def play(self, sid):     self._set(sid, playing=True)
    def stop(self, sid):     self._set(sid, playing=False)
    def reset(self, sid):    self._set(sid, idx=30, playing=False)
    def set_speed(self, sid, s): self._set(sid, speed=float(s))

    def _set(self, sid, **kw):
        with self.lock:
            if sid in self.sessions:
                self.sessions[sid].update(kw)

    def step(self, sid):
        with self.lock:
            s = self.sessions.get(sid)
            if not s: return None
            if s["playing"] and s["idx"] < len(s["df"]):
                s["idx"] += 1
            return s["df"].iloc[: s["idx"]].copy()

replay_state = ReplayState()