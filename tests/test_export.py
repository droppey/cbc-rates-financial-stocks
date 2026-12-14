import json

import numpy as np
import pandas as pd
import pytest

from study import export
from study.config import ROOT

DAYS = pd.bdate_range("2020-01-01", periods=40)


def load_study(path):
    text = path.read_text(encoding="utf-8")
    return json.loads(text[len("window.STUDY = "):].rstrip().rstrip(";"))


def test_write_data_js_is_valid_assignment(tmp_path):
    export.write_data_js(export.clean({"a": float("nan"), "b": 0.1234567}), tmp_path / "d.js")
    text = (tmp_path / "d.js").read_text(encoding="utf-8")
    assert text.startswith("window.STUDY = ") and text.rstrip().endswith(";")
    assert json.loads(text[len("window.STUDY = "):].rstrip().rstrip(";")) == {"a": None, "b": 0.123457}


def test_per_event_results_has_three_groups_and_diff():
    ar = pd.DataFrame(np.random.default_rng(3).normal(0, 0.01, (40, 3)), index=DAYS, columns=["2886", "2892", "2882"])
    ev = pd.DataFrame({"event_id": ["e1", "e2"], "direction": ["hike", "cut"], "day0": [DAYS[10], DAYS[25]]})
    pe = export.per_event_results(ar, ev)
    assert len(pe) == 6 and set(pe.group) == {"bank", "life", "diff"}
    for _, g in pe.groupby("event_id"):
        d = g.set_index("group").d0_4
        assert d["diff"] == pytest.approx(d["life"] - d["bank"])
    assert all(len(p) == 10 for p in pe.path)


def test_summary_block_counts_events_per_direction():
    pe = pd.DataFrame({"event_id": ["a", "b", "c"], "direction": ["hike"] * 3, "group": ["bank"] * 3,
                       "pre": [0.0] * 3, "d0": [0.0] * 3, "d0_2": [0.0] * 3, "d0_4": [0.01, 0.02, 0.03]})
    s = export.summary_block(pe, {("hike", "bank"): 0.5})
    assert s["hike"]["bank"]["d0_4"]["n"] == 3 and s["hike"]["bank"]["d0_4"]["mean"] == pytest.approx(0.02)
    assert s["hike"]["bank"]["placebo_p"] == 0.5
    assert export.summary_block(pe, None)["hike"]["bank"]["placebo_p"] is None


def test_drilldown_is_cumulative():
    ret = pd.DataFrame({"2882": [0.1] * 40, "2881": [0.1] * 40}, index=DAYS)
    ret.loc[DAYS[12], "2881"] = np.nan  # 視窗裡缺一天 → 不放
    d = export.drilldown(ret, pd.Series(0.1, index=DAYS), DAYS[10], ["2882", "2881"])
    assert len(d["market"]) == 10 and d["market"][:2] == pytest.approx([0.1, 0.21])
    assert list(d["stocks"]) == ["2882"] and d["stocks"]["2882"][:2] == pytest.approx([0.1, 0.21])


def test_generated_data_js_matches_spec():
    s = load_study(ROOT / "site" / "data.js")
    assert (s["meta"]["n_events"], s["meta"]["n_hike"], s["meta"]["n_cut"]) == (42, 27, 15)
    assert s["meta"]["price_index_events"] == ["2002-06-28", "2002-11-12"]
    assert len(s["events"]) == 42
    assert all(len(e["market_path"]) == 10 and e["bank"]["d0_4"] is not None
               and e["life"]["d0_4"] is not None for e in s["events"])
    assert all(len(s["paths"][d][g]) == 10 for d in ("hike", "cut") for g in ("bank", "life"))
