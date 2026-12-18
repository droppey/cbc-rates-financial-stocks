"""Power of the one-sample two-sided t-test, for effects chosen in advance (not the observed one)."""
import numpy as np
from scipy import optimize, stats


def power(sd: float, n: int, effect: float, alpha: float = 0.05) -> float:
    df, nc = n - 1, effect / (sd / np.sqrt(n))
    crit = stats.t.ppf(1 - alpha / 2, df)
    # P(T < -crit | nc) = P(T > crit | -nc); scipy's nct.cdf returns NaN deep in the tail, nct.sf does not
    return float(stats.nct.sf(crit, df, nc) + stats.nct.sf(crit, df, -nc))


def mde(sd: float, n: int, alpha: float = 0.05, target: float = 0.8) -> float:
    if n < 2:
        raise ValueError("n must be at least 2")
    if sd <= 0:
        raise ValueError("sd must be positive")
    if not (alpha < target < 1):
        raise ValueError("target must lie strictly between alpha and 1")
    se = sd / np.sqrt(n)  # expand hi when df is tiny (e.g. n = 2) or target is high
    lo, hi = 1e-12 * se, 10 * se
    while power(sd, n, hi, alpha) < target:
        hi *= 2
    return float(optimize.brentq(lambda x: power(sd, n, x, alpha) - target, lo, hi))
