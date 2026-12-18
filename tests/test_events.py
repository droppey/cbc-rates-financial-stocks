import re
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from study import events
from study.config import ROOT

FIX = Path(__file__).parent / "fixtures" / "cbc_rates.html"
TD = pd.bdate_range("2024-03-18", "2024-03-29").drop(pd.Timestamp("2024-03-25"))  # 3/25 當成休市


def changes():
    return events.rate_changes(events.parse_rate_table(FIX.read_text(encoding="utf-8")), date(2002, 1, 1))


def change_rows(*effective):
    n = len(effective)
    return pd.DataFrame({"effective_date": pd.to_datetime(list(effective)), "new_rate": [2.0] * n,
                         "change_pp": [0.125] * n, "direction": ["hike"] * n})


def announcement(effective, announced, time):
    return pd.DataFrame({"effective_date": [pd.Timestamp(effective)], "announce_date": [pd.Timestamp(announced)],
                         "announce_time": [time], "session": ["定期"], "source_url": ["https://x"], "note": [""]})


def test_parse_real_table():
    rows = events.parse_rate_table(FIX.read_text(encoding="utf-8"))
    assert len(rows) == 54
    assert rows[0] == (date(2000, 12, 29), 4.625) and rows[-1] == (date(2024, 3, 22), 2.0)


def test_rate_changes_since_2002():
    ch = changes()
    assert len(ch) == 42
    assert (ch.direction == "hike").sum() == 27 and (ch.direction == "cut").sum() == 15
    assert ch.change_pp.min() == -0.75 and ch.change_pp.max() == 0.25


def test_rate_changes_fixes_the_2004_typo_in_the_table():
    # 央行表格寫 2004/12/13，93/12/30 新聞稿寫自 12 月 31 日起實施
    dates = set(changes().effective_date)
    assert pd.Timestamp("2004-12-31") in dates and pd.Timestamp("2004-12-13") not in dates


def test_rate_changes_drops_first_row_with_no_prior_rate():
    rows = [(date(2002, 1, 1), 2.0), (date(2002, 6, 28), 1.75)]
    ch = events.rate_changes(rows, date(2002, 1, 1))
    assert len(ch) == 1
    assert ch.loc[0, "effective_date"] == pd.Timestamp("2002-06-28")
    assert ch.loc[0, "direction"] == "cut"


def test_parse_rejects_duplicate_dates():
    row = "<tr><td>2024/3/22</td><td>2</td></tr>"
    with pytest.raises(ValueError):
        events.parse_rate_table(f"<table>{row}{row}</table>")


def test_day_zero_after_close_is_next_trading_day():
    assert events.day_zero(date(2024, 3, 21), "16:00", TD) == pd.Timestamp("2024-03-22")


def test_day_zero_unknown_time_counts_as_after_close():
    assert events.day_zero(date(2024, 3, 21), "", TD) == pd.Timestamp("2024-03-22")


def test_day_zero_before_close_is_same_day():
    assert events.day_zero(date(2024, 3, 21), "10:00", TD) == pd.Timestamp("2024-03-21")


def test_day_zero_skips_weekend_and_holiday():
    assert events.day_zero(date(2024, 3, 22), "16:00", TD) == pd.Timestamp("2024-03-26")
    assert events.day_zero(date(2024, 3, 24), "", TD) == pd.Timestamp("2024-03-26")


def test_build_events_requires_every_announcement():
    with pytest.raises(ValueError):
        events.build_events(change_rows("2024-03-22", "2024-03-26"), announcement("2024-03-22", "2024-03-21", ""), TD)


def test_build_events_adds_day0_and_flags_assumed_times():
    ev = events.build_events(change_rows("2024-03-22"), announcement("2024-03-22", "2024-03-21", ""), TD)
    assert ev.loc[0, "event_id"] == "2024-03-22"
    assert ev.loc[0, "day0"] == pd.Timestamp("2024-03-22") and ev.loc[0, "assumed"]


def test_announcements_cover_all_42_with_sources():
    ann = events.load_announcements(ROOT / "data" / "announcements.csv")
    assert sorted(ann.effective_date) == sorted(changes().effective_date)
    assert ann.source_url.str.startswith("http").all()
    assert ann.session.isin(["定期", "臨時"]).all()
    assert all(re.fullmatch(r"(\d\d:\d\d)?", t) for t in ann.announce_time)  # 空白要是 ""，不是 NaN
