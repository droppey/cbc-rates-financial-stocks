"""Power of the one-sample two-sided t-test, for effects chosen in advance (not the observed one)."""
import numpy as np
from scipy import optimize, stats


def power(sd: float, n: int, effect: float, alpha: float = 0.05) -> float:
    df, nc = n - 1, effect / (sd / np.sqrt(n))
    crit = stats.t.ppf(1 - alpha / 2, df)
    # P(T < -crit | nc) = P(T > crit | -nc); scipy's nct.cdf returns NaN deep in the tail, nct.sf does not
    return float(stats.nct.sf(crit, df, nc) + stats.nct.sf(crit, df, -nc))


def mde(sd: float, n: int, alpha: float = 0.05, target: float = 0.8) -> float:
    se = sd / np.sqrt(n)  # the 80% MDE is about 3 standard errors
    return float(optimize.brentq(lambda x: power(sd, n, x, alpha) - target, 1e-12 * se, 10 * se))
