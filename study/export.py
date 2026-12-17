"""Assemble per-event results and write the site data file."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from study.config import BANK, LIFE
from study.eventstudy import event_window, group_mean, ttest, window_cars

WINDOWS = ("pre", "d0", "d0_2", "d0_4")


def per_event_results(ar: pd.DataFrame, ev: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for e in ev.itertuples():
        w = event_window(ar, e.day0)
        bank, life = group_mean(w, BANK), group_mean(w, LIFE)
        for group, s in (("bank", bank), ("life", life), ("diff", life - bank)):
            rows.append({"event_id": e.event_id, "direction": e.direction, "day0": e.day0, "group": group,
                         **window_cars(s), "path": s.cumsum(skipna=False).tolist()})
    return pd.DataFrame(rows)


def per_stock_results(ar: pd.DataFrame, ev: pd.DataFrame, ids: list[str]) -> pd.DataFrame:
    rows = []
    for e in ev.itertuples():
        w = event_window(ar, e.day0)
        rows += [{"event_id": e.event_id, "direction": e.direction, "stock": sid, "d0_4": window_cars(w[sid])["d0_4"]}
                 for sid in ids if sid in w.columns]
    return pd.DataFrame(rows)


def summary_block(per_event: pd.DataFrame, placebo: dict | None) -> dict:
    out = {}
    for (direction, group), g in per_event.groupby(["direction", "group"]):
        out.setdefault(direction, {})[group] = {w: ttest(g[w]) for w in WINDOWS} | {
            "placebo_p": None if placebo is None else placebo.get((direction, group))}
    return out


def drilldown(stock_ret: pd.DataFrame, mkt_ret: pd.Series, day0: pd.Timestamp, ids: list[str]) -> dict:
    grow = lambda s: ((1 + s).cumprod() - 1).tolist()
    stocks = event_window(stock_ret[[i for i in ids if i in stock_ret.columns]], day0)
    return {"market": grow(event_window(mkt_ret.to_frame("m"), day0)["m"]),
            "stocks": {sid: grow(stocks[sid]) for sid in stocks.columns}}


def clean(obj):
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        return None if np.isnan(obj) else round(float(obj), 6) + 0.0  # + 0.0 turns −0.0 into 0.0
    return obj


def write_data_js(payload: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, ensure_ascii=False, allow_nan=False)
    path.write_text(f"window.STUDY = {body};\n", encoding="utf-8")


def write_json(payload: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=1)
    path.write_bytes((body + "\n").encode("utf-8"))
