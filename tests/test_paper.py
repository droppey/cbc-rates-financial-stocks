import json

import run
from study.config import RESULTS_JSON, ROOT


def _results() -> dict:
    return json.loads(RESULTS_JSON.read_text(encoding="utf-8"))


def test_results_json_matches_data_js_except_power():
    js = (ROOT / "site" / "data.js").read_text(encoding="utf-8")
    res = _results()
    assert set(res.pop("power")) == {"cut", "hike"}
    assert res == json.loads(js[js.index("{"):js.rindex("}") + 1])


def test_power_block_reports_set_effects():
    for d in ("cut", "hike"):
        p = _results()["power"][d]
        assert set(p["at"]) == {"0.01", "0.02", "0.03"}
        assert p["at"]["0.01"] < p["at"]["0.02"] < p["at"]["0.03"]
        assert p["mde"] > 0 and p["n"] >= 2


def test_paper_compiles(tmp_path):
    out = tmp_path / "paper.pdf"
    run.paper(out)
    assert out.read_bytes().startswith(b"%PDF")


def test_pdf_is_deterministic(tmp_path):
    a, b = tmp_path / "a.pdf", tmp_path / "b.pdf"
    run.paper(a)
    run.paper(b)
    assert a.read_bytes() == b.read_bytes()
