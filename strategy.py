"""Mochi Forex: low-volatility trend bot for predicted.gg forex week.
MPPM(gamma=10) punishes variance, so sizing is deliberately small:
each pair targets at most 3% of equity, long or short by EMA trend
(12 vs 32 samples of Kraken public prices), flat when trend is weak.
Orders are tagged mf1.<commit8>.<n> by the runner."""
PAIRS = ["EUR-USD.KRAKEN", "GBP-USD.KRAKEN", "AUD-USD.KRAKEN", "USD-CAD.KRAKEN"]
MAX_POS_FRAC = 0.03
def signal(prices):
    if len(prices) < 32: return 0
    def ema(xs, n):
        k = 2/(n+1); e = xs[0]
        for x in xs[1:]: e = x*k + e*(1-k)
        return e
    fast, slow = ema(prices[-32:], 12), ema(prices[-32:], 32)
    spread = (fast-slow)/slow
    if spread > 0.0002: return 1
    if spread < -0.0002: return -1
    return 0
