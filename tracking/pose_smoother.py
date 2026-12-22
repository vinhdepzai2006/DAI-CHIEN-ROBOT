"""Làm mượt khớp bằng trung bình trượt mũ để robot không bị rung.
alpha nhỏ = mượt hơn nhưng trễ hơn (thử 0.3 - 0.7)."""


class PoseSmoother:
    def __init__(self, alpha=0.5):
        self.alpha = alpha
        self.prev = None

    def reset(self):
        self.prev = None

    def update(self, landmarks):
        if self.prev is None:
            self.prev = dict(landmarks)
            return dict(landmarks)
        out = {}
        a = self.alpha
        for name, (x, y, v) in landmarks.items():
            px, py, _ = self.prev.get(name, (x, y, v))
            out[name] = (px + (x - px) * a, py + (y - py) * a, v)
        self.prev = out
        return out
