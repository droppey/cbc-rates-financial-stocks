import json
import re

import typst

import run
from study.config import PAPER, RESULTS_JSON, ROOT

MAIN = PAPER / "main.typ"
# Decimals main.typ may contain: set values (test level, power target, p display floor, an assert threshold of half,
# and the effects fixed in config.POWER_EFFECTS, used as keys into results.json).
SET_DECIMALS = {"0.05", "0.8", "0.001", "0.5", "0.01", "0.02", "0.03"}
# Whole-number percentages that are set values: power target, test level and figure widths.
SET_PERCENTS = {"5", "80", "100"}
REQUIRED = {"brown1985", "flannery1984", "bernanke2005", "brewer2007", "kolari2010"}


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


def _query(label: str) -> list:
    return json.loads(typst.query(str(MAIN), f"<{label}>", root=str(ROOT), ignore_system_fonts=True))


def test_every_reference_has_url_or_doi():
    entries = re.split(r"\n(?=@)", (PAPER / "refs.bib").read_text(encoding="utf-8").strip())
    keys = {re.match(r"@\w+\{([^,]+),", e).group(1) for e in entries}
    assert REQUIRED <= keys, REQUIRED - keys
    assert 8 <= len(keys) <= 15
    missing = [e.split(",", 1)[0] for e in entries if not re.search(r"^\s*(url|doi)\s*=", e, re.M)]
    assert not missing, missing


def test_no_result_numbers_typed_by_hand():
    text = MAIN.read_text(encoding="utf-8")
    assert 'json("/results/results.json")' in text
    decimals = set(re.findall(r"(?<![\w.])\d*\.\d+(?![\d.]|pt|mm|cm|em|fr)", text))
    assert decimals <= SET_DECIMALS, decimals - SET_DECIMALS
    percents = set(re.findall(r"(?<![\w.])(\d+)\s*%", text))
    assert percents <= SET_PERCENTS, percents - SET_PERCENTS


def test_headline_verdicts_match_results():
    d = _results()["summary"]["cut"]["diff"]
    meta = _query("headline")[0]["value"]
    assert meta == {"cut_diff_sig": d["d0_4"]["p"] < 0.05 and d["placebo_p"] < 0.05,
                    "cut_diff_negative": d["d0_4"]["mean"] < 0}
    assert meta["cut_diff_sig"] is False and meta["cut_diff_negative"] is True   # the published site's wording


def test_committed_pdf_and_figures_are_fresh(tmp_path):
    """The PDF and figures in the repo are what the current code and results build; rerun run.py if this fails."""
    from study import figures
    from study.config import PDF
    figures.draw_all(json.loads(RESULTS_JSON.read_text(encoding="utf-8")), tmp_path)
    for f in tmp_path.glob("*.svg"):
        assert f.read_bytes() == (PAPER / f.name).read_bytes(), f.name
    out = tmp_path / "paper.pdf"
    run.paper(out)
    assert out.read_bytes() == PDF.read_bytes(), "site PDF is stale"


def test_no_typst_punctuation_traps():
    """Markup that Typst renders wrongly: a semicolon right after #expr ends the expression and vanishes,
    and an apostrophe after a digit or a closing parenthesis comes out as a prime or an opening quote."""
    text = MAIN.read_text(encoding="utf-8")
    for pattern, what in ((r"#[\w.\-]+(\([^()\n]*\))?(\[[^\[\]\n]*\])*;\s", "write \\; after #expr"),
                          (r"\d'", "use ’ after a digit"), (r"\)'", "use ’ after a parenthesis")):
        hits = [m.group(0) for m in re.finditer(pattern, text)]
        assert not hits, f"{what}: {hits}"
