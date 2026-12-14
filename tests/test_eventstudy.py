import numpy as np
import pandas as pd
import pytest

from study import eventstudy

DAYS = pd.bdate_range("2020-01-01", periods=40)


def make_ar():
    rng = np.random.default_rng(0)
    return pd.DataFrame(rng.normal(0, 0.01, (40, 3)), index=DAYS, columns=["a", "b", "c"])


def test_abnormal_returns_subtract_market():
    stocks = pd.DataFrame({"a": [0.03, 0.01], "b": [0.0, -0.02]}, index=DAYS[:2])
    ar = eventstudy.abnormal_returns(stocks, pd.Series([0.01, -0.01], index=DAYS[:2]))
    assert ar["a"].tolist() == pytest.approx([0.02, 0.02])
    assert ar["b"].tolist() == pytest.approx([-0.01, -0.01])


def test_event_window_relative_index_and_values():
    ar = make_ar()
    w = eventstudy.event_window(ar, DAYS[20])
    assert list(w.index) == list(range(-5, 5))
    assert w.loc[0].tolist() == ar.loc[DAYS[20]].tolist()
    assert w.loc[-5].tolist() == ar.loc[DAYS[15]].tolist()


def test_window_drops_stock_with_gap():
    ar = make_ar()
    ar.loc[DAYS[22], "a"] = np.nan  # 第 +2 天
    assert list(eventstudy.event_window(ar, DAYS[20]).columns) == ["b", "c"]


def test_event_window_rejects_day0_near_edge():
    with pytest.raises(ValueError):
        eventstudy.event_window(make_ar(), DAYS[2])
    with pytest.raises(ValueError):
        eventstudy.event_window(make_ar(), pd.Timestamp("2020-01-04"))  # 週六，不是交易日


def test_group_mean_uses_available_members_and_nan_when_none():
    w = pd.DataFrame({"a": [1.0, 2.0], "b": [3.0, 4.0]}, index=[0, 1])
    assert eventstudy.group_mean(w, ["a", "b", "zz"]).tolist() == [2.0, 3.0]
    none = eventstudy.group_mean(w, ["zz"])
    assert len(none) == 2 and none.isna().all()


def test_window_cars_sums():
    cars = eventstudy.window_cars(pd.Series([0.01] * 10, index=range(-5, 5)))
    assert cars == pytest.approx({"pre": 0.05, "d0": 0.01, "d0_2": 0.03, "d0_4": 0.05})


def test_daily_car04_matches_event_window():
    ar = make_ar()
    ar.loc[DAYS[22], "a"] = np.nan
    m = ["a", "b", "c"]
    daily = eventstudy.daily_car04(ar, m)
    for d in (DAYS[20], DAYS[30]):  # 第一個視窗少了 a，第二個三檔都在
        assert daily[d] == pytest.approx(
            eventstudy.window_cars(eventstudy.group_mean(eventstudy.event_window(ar, d), m))["d0_4"])
    assert np.isnan(daily[DAYS[2]])  # 視窗超出資料範圍


def test_placebo_candidates_exclude_neighbourhood():
    c = eventstudy.placebo_candidates(DAYS, [DAYS[20]])
    assert list(c) == list(DAYS[5:10]) + list(DAYS[31:36])


def test_placebo_p_detects_planted_effect():
    s = pd.Series(0.0, index=DAYS)
    real = DAYS[[10, 20]]
    s[real] = 1.0
    assert eventstudy.placebo_p(s, real, DAYS.difference(real), n_iter=200) == pytest.approx(1 / 201)


def test_placebo_p_is_nan_without_real_values():  # 真實那幾天都沒有資料，不能算成顯著
    s = pd.Series(0.0, index=DAYS)
    real = DAYS[[10, 20]]
    s[real] = np.nan
    assert np.isnan(eventstudy.placebo_p(s, real, DAYS.difference(real), n_iter=50))


def test_placebo_p_is_reproducible():
    s = pd.Series(np.random.default_rng(1).normal(size=40), index=DAYS)
    real, cands = DAYS[[5, 6]], DAYS[10:]
    assert eventstudy.placebo_p(s, real, cands, n_iter=100, seed=7) == eventstudy.placebo_p(s, real, cands, n_iter=100, seed=7)


def test_ttest_known_values():
    r = eventstudy.ttest([1.0, 2.0, 3.0])
    assert r["mean"] == 2.0 and r["n"] == 3
    assert r["t"] == pytest.approx(3.4641, abs=1e-4) and r["p"] == pytest.approx(0.0742, abs=1e-3)
