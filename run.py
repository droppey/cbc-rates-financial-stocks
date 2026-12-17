"""Run the whole study: CBC table → events → returns → event study → site/data.js → paper (`run.py paper`: only the PDF)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import typst

from study import eventstudy as es
from study import events, export, figures, net, power, prices
from study.config import (BANK, CRISIS_YEARS, DATA_END, DATA_START, HI, LIFE, LO, NAMES, PAPER, PDF, PDF_TIMESTAMP,
                          POWER_EFFECTS, RAW, RESULTS_JSON, ROOT, SINCE)

GROUPS = ("bank", "life", "diff")
OUT = ROOT / "site" / "data.js"


def power_block(per_event: pd.DataFrame) -> dict:
    out = {}
    for d, g in per_event[per_event.group == "diff"].groupby("direction"):
        x = g.d0_4.dropna()
        sd, n = float(x.std(ddof=1)), len(x)
        out[d] = {"sd": sd, "n": n, "mde": power.mde(sd, n), "at": {str(e): power.power(sd, n, e) for e in POWER_EFFECTS}}
    return export.clean(out)


def main() -> None:
    page = net.fetch_text(events.CBC_URL, RAW / "cbc_rates.html")
    changes = events.rate_changes(events.parse_rate_table(page), SINCE)
    days = prices.trading_days()
    ev = events.build_events(changes, events.load_announcements(ROOT / "data" / "announcements.csv"), days)
    ids = BANK + LIFE
    stock_ret, mkt = prices.load_stock_returns(ids, days), prices.load_market_returns(days)
    ar = es.abnormal_returns(stock_ret, mkt)
    per_event = export.per_event_results(ar, ev)
    per_stock = export.per_stock_results(ar, ev, ids)

    daily = {"bank": es.daily_car04(ar, BANK), "life": es.daily_car04(ar, LIFE)}
    daily["diff"] = daily["life"] - daily["bank"]
    candidates = es.placebo_candidates(days, ev.day0)
    placebo = {(d, g): es.placebo_p(daily[g], pd.DatetimeIndex(ev.day0[ev.direction == d]), candidates)
               for d in ("hike", "cut") for g in GROUPS}
    summary = export.summary_block(per_event, placebo)
    calm = per_event[~per_event.day0.dt.year.isin(CRISIS_YEARS)]

    tri = net.finmind("TaiwanStockTotalReturnIndex", "TAIEX", DATA_START, DATA_END)
    tri_start = pd.Timestamp(min(r["date"] for r in tri))  # before this day the market return is the price index
    pos = {d: k for k, d in enumerate(days)}
    cars = per_event.set_index(["event_id", "group"])
    event_rows = []
    for e in ev.itertuples():
        dd = export.drilldown(stock_ret, mkt, e.day0, ids)
        event_rows.append({
            "id": e.event_id, "effective_date": f"{e.effective_date:%Y-%m-%d}",
            "announce_date": f"{e.announce_date:%Y-%m-%d}", "announce_time": e.announce_time,
            "assumed": e.assumed, "session": e.session, "source_url": e.source_url, "note": e.note,
            "day0": f"{e.day0:%Y-%m-%d}", "new_rate": e.new_rate, "change_pp": e.change_pp, "direction": e.direction,
            **{g: {w: cars.loc[(e.event_id, g), w] for w in export.WINDOWS} for g in ("bank", "life")},
            "market_path": dd["market"], "stock_paths": dd["stocks"]})

    payload = {
        "data_through": DATA_END,
        "meta": {"n_events": len(ev), "n_hike": int((ev.direction == "hike").sum()),
                 "n_cut": int((ev.direction == "cut").sum()), "rel_days": list(range(LO, HI + 1)),
                 "names": NAMES, "bank": BANK, "life": LIFE,
                 "price_index_events": [e.event_id for e in ev.itertuples() if days[pos[e.day0] + LO] <= tri_start]},
        "summary": summary,
        "robust": {"ex_crisis": export.summary_block(calm, None),
                   "per_stock": {d: {sid: {"mean": g.d0_4.mean(), "n": len(g)} for sid, g in sub.groupby("stock")}
                                 for d, sub in per_stock.groupby("direction")}},
        "paths": {d: {g: np.mean(sub[sub.group == g].path.tolist(), axis=0).tolist() for g in ("bank", "life")}
                  for d, sub in per_event.groupby("direction")},
        "events": event_rows,
    }
    clean = export.clean(payload)
    export.write_data_js(clean, OUT)
    # Power is for the paper only (added after the site went live), so data.js stays as published.
    export.write_json(clean | {"power": power_block(per_event)}, RESULTS_JSON)
    figures.draw_all(clean, PAPER)

    for d, label in (("hike", "升息"), ("cut", "降息")):
        for g in GROUPS:
            s = summary[d][g]
            print(f"{label} {g:<4} d0_4 平均 {s['d0_4']['mean']:+.3%}  t 檢定 p={s['d0_4']['p']:.3f}  "
                  f"安慰劑 p={s['placebo_p']:.3f}  n={s['d0_4']['n']}")
    print(f"wrote {OUT.relative_to(ROOT).as_posix()}")


def paper(output: Path = PDF) -> None:
    # Typst's bundled fonts only and a fixed timestamp, so the same results give the same PDF bytes anywhere.
    typst.compile(str(PAPER / "main.typ"), output=str(output), root=str(ROOT),
                  timestamp=PDF_TIMESTAMP, ignore_system_fonts=True)
    print(f"wrote {output.relative_to(ROOT).as_posix() if output.is_relative_to(ROOT) else output}")


if __name__ == "__main__":
    if sys.argv[1:] != ["paper"]:
        main()
    paper()
