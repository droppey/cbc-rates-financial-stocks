"""The rate-change event table: what the central bank did, when the market could react."""
import html
import re
from datetime import date, datetime, time
from pathlib import Path

import pandas as pd

CBC_URL = "https://www.cbc.gov.tw/tw/lp-640-1-1-60.html"
CLOSE = time(13, 30)
DATE = re.compile(r"\d{4}/\d{1,2}/\d{1,2}")
# The CBC table says 2004/12/13; the 2004-12-30 press release says the hike took effect on 12/31.
TABLE_ERRATA = {date(2004, 12, 13): date(2004, 12, 31)}


def _cells(tr: str) -> list[str]:
    return [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
            for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S | re.I)]


def parse_rate_table(page: str) -> list[tuple[date, float]]:
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S | re.I):
        cells = _cells(tr)
        if len(cells) >= 2 and (m := DATE.match(cells[0])):
            rows.append((datetime.strptime(m.group(), "%Y/%m/%d").date(), float(cells[1])))
    if not rows:
        raise ValueError("no rate rows found: the CBC page layout may have changed")
    if len({d for d, _ in rows}) != len(rows):
        raise ValueError("the rate table lists a date twice")
    return sorted(rows)


def rate_changes(rows: list[tuple[date, float]], since: date) -> pd.DataFrame:
    df = pd.DataFrame([(TABLE_ERRATA.get(d, d), r) for d, r in rows], columns=["effective_date", "new_rate"])
    df["effective_date"] = pd.to_datetime(df.effective_date)
    df = df.sort_values("effective_date")
    df["change_pp"] = df.new_rate.diff().round(4)  # the first row since `since` compares with the row before it
    df = df[(df.effective_date >= pd.Timestamp(since)) & df.change_pp.notna() & (df.change_pp != 0)].copy()
    df["direction"] = df.change_pp.map(lambda x: "hike" if x > 0 else "cut")
    return df.reset_index(drop=True)


def day_zero(announce_date: date, announce_time: str, trading_days: pd.DatetimeIndex) -> pd.Timestamp:
    day = pd.Timestamp(announce_date)
    if announce_time and day in trading_days and datetime.strptime(announce_time, "%H:%M").time() < CLOSE:
        return day
    later = trading_days[trading_days > day]
    if later.empty:
        raise ValueError(f"no trading day after {day.date()}")
    return later.min()


def load_announcements(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    for col in ("effective_date", "announce_date"):
        df[col] = pd.to_datetime(df[col])
    return df


def build_events(changes: pd.DataFrame, announcements: pd.DataFrame,
                 trading_days: pd.DatetimeIndex) -> pd.DataFrame:
    ev = changes.merge(announcements, on="effective_date", how="left", validate="one_to_one")
    missing = ev.effective_date[ev.announce_date.isna()]
    if len(missing):
        raise ValueError(f"no announcement for {[d.date().isoformat() for d in missing]}")
    ev["event_id"] = ev.effective_date.dt.strftime("%Y-%m-%d")
    # 假日宣布不需要時間：第 0 天一定是下一個交易日
    ev["assumed"] = (ev.announce_time == "") & ev.announce_date.isin(trading_days)
    ev["day0"] = [day_zero(d, t, trading_days) for d, t in zip(ev.announce_date, ev.announce_time)]
    return ev
