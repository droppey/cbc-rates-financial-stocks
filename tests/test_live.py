import random

import pandas as pd
import pytest

from study import net, prices
from study.config import BANK, DATA_END, DATA_START, LIFE


@pytest.mark.live
def test_finmind_matches_twse_on_random_samples():
    rng = random.Random(20261214)
    days = [d for d in prices.trading_days() if d >= pd.Timestamp("2010-01-04")]
    checked = 0
    for _ in range(5):
        sid, day = rng.choice(BANK + LIFE), rng.choice(days)
        rows = net.finmind("TaiwanStockPrice", sid, DATA_START, DATA_END)
        finmind_close = prices.closes_frame({sid: rows}, pd.DatetimeIndex([day])).iloc[0, 0]
        if pd.isna(finmind_close):  # 那天沒有收盤價（例如還沒上市）就不比
            continue
        assert finmind_close == pytest.approx(prices.twse_close(sid, day.date())), (sid, day.date())
        checked += 1
    assert checked > 0
