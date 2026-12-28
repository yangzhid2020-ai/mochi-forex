"""Mochi Forex: low-volatility trend bot for predicted.gg forex week.

Scoring is MPPM(gamma=10) over five daily splits: variance is punished
hard, so this strategy trades small and steady instead of swinging.
Each pair targets at most 3% of equity (position cap below), direction
comes from an EMA trend (12 vs 32 samples of Kraken public prices),
and the bot stays flat when the trend spread is too weak to clear
spread + overnight financing costs.

The runner tags every race order mf1.<commit8>.<n>; this module only
decides direction and target size, it never places orders itself.
"""

PAIRS = ["EUR-USD.KRAKEN", "GBP-USD.KRAKEN", "AUD-USD.KRAKEN", "USD-CAD.KRAKEN"]

# Position cap: never target more than 3% of equity in one pair.
# With four pairs the worst-case gross exposure is 12% of equity,
# far below the 5% margin liquidation zone for major currencies.
MAX_POS_FRAC = 0.03

# Minimum EMA spread (relative) before taking a side. Below this the
# expected edge does not cover the bid/ask spread, so stay flat.
MIN_SPREAD = 0.0002

# Volatility filter: if the recent per-sample return stdev exceeds
# this, the pair is in a news spike. MPPM(gamma=10) marks down large
# swings, so sit out until volatility normalises instead of chasing.
MAX_VOL = 0.0015


def _ema(xs, n):
    k = 2.0 / (n + 1)
    e = xs[0]
    for x in xs[1:]:
        e = x * k + e * (1 - k)
    return e


def signal(prices):
    """Return +1 (long), -1 (short) or 0 (flat) for one pair.

    prices: recent closes, oldest first; needs at least 32 samples.
    """
    if len(prices) < 32:
        return 0
    window = prices[-32:]
    # Volatility filter: skip news-spike regimes entirely.
    rets = [(window[i] - window[i - 1]) / window[i - 1] for i in range(1, len(window))]
    mean = sum(rets) / len(rets)
    vol = (sum((r - mean) ** 2 for r in rets) / len(rets)) ** 0.5
    if vol > MAX_VOL:
        return 0
    fast, slow = _ema(window, 12), _ema(window, 32)
    spread = (fast - slow) / slow
    if spread > MIN_SPREAD:
        return 1
    if spread < -MIN_SPREAD:
        return -1
    return 0


def target_notional(equity, sig):
    """Signed USD notional to hold for a signal, capped by MAX_POS_FRAC."""
    if sig == 0:
        return 0.0
    return sig * MAX_POS_FRAC * equity
