"""Event-study core: abnormal returns, event windows, t-tests and the placebo test."""
import numpy as np
import pandas as pd
from scipy import stats

from study.config import EXCLUDE_AROUND, HI, LO, N_PLACEBO, SEED


def abnormal_returns(stock_ret: pd.DataFrame, mkt_ret: pd.Series) -> pd.DataFrame:
    return stock_ret.sub(mkt_ret, axis=0)


def event_window(ar: pd.DataFrame, day0: pd.Timestamp, lo: int = LO, hi: int = HI) -> pd.DataFrame:
    if day0 not in ar.index:
        raise ValueError(f"{day0} is not a trading day")
    k = ar.index.get_loc(day0)
    if k + lo < 0 or k + hi >= len(ar):
        raise ValueError(f"the window around {day0.date()} runs past the data")
    window = ar.iloc[k + lo:k + hi + 1].set_axis(pd.RangeIndex(lo, hi + 1))
    return window.dropna(axis=1)  # only stocks with every day of the window


def group_mean(window: pd.DataFrame, members: list[str]) -> pd.Series:
    return window[[m for m in members if m in window.columns]].mean(axis=1)


def window_cars(mean_ar: pd.Series) -> dict[str, float]:
    total = lambda a, b: float(mean_ar.loc[a:b].sum(skipna=False))
    return {"pre": total(LO, -1), "d0": total(0, 0), "d0_2": total(0, 2), "d0_4": total(0, 4)}


def daily_car04(ar: pd.DataFrame, members: list[str], lo: int = LO, hi: int = HI) -> pd.Series:
    """Every trading day as day 0 at once: the group's mean CAR over days 0..4."""
    x = ar[[m for m in members if m in ar.columns]]
    full = x.notna().astype(int).rolling(hi - lo + 1).sum().shift(-hi) == hi - lo + 1
    return x.rolling(5).sum().shift(-4).where(full).mean(axis=1)


def ttest(values) -> dict:
    x = pd.Series(values, dtype=float).dropna()
    t, p = stats.ttest_1samp(x, 0.0) if len(x) >= 2 else (np.nan, np.nan)
    return {"mean": float(x.mean()), "t": float(t), "p": float(p), "n": len(x)}


def placebo_candidates(days: pd.DatetimeIndex, day0s, exclude: int = EXCLUDE_AROUND,
                       lo: int = LO, hi: int = HI) -> pd.DatetimeIndex:
    k = np.arange(len(days))
    ok = (k + lo >= 0) & (k + hi < len(days))
    for d in day0s:
        ok &= np.abs(k - days.get_loc(d)) > exclude
    return days[ok]


def placebo_p(series: pd.Series, real_days, candidates: pd.DatetimeIndex,
              n_iter: int = N_PLACEBO, seed: int = SEED) -> float:
    real = series.reindex(real_days).dropna()
    if real.empty:
        return float("nan")
    pool = series.reindex(candidates).dropna().to_numpy()
    rng = np.random.default_rng(seed)
    sims = np.array([pool[rng.choice(len(pool), size=len(real), replace=False)].mean() for _ in range(n_iter)])
    return (1 + int((np.abs(sims) >= abs(real.mean())).sum())) / (1 + n_iter)
