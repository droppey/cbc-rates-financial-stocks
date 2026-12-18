import json
import re

from study.config import ROOT

HTML = (ROOT / "site" / "index.html").read_text(encoding="utf-8")


def test_site_loads_data_without_fetch():
    assert '<script src="data.js"></script>' in HTML
    assert "fetch(" not in HTML and "XMLHttpRequest" not in HTML


def test_site_loads_no_external_resources():
    assert not re.search(r'<(script|img|link|iframe)[^>]+(src|href)="(https?:)?//', HTML)


def test_site_basics():
    assert '<html lang="zh-Hant">' in HTML and "prefers-color-scheme" in HTML and 'name="viewport"' in HTML


def test_site_states_required_limitations():
    for phrase in ["事件少", "意料", "其他新聞", "業務組成", "日資料"]:
        assert phrase in HTML


def test_site_explains_2002_price_index():
    assert "價格指數" in HTML


def test_headline_filled():
    assert "<!-- HEADLINE -->" not in HTML


def _headline():
    return re.search(r'<h1 class="headline">(.*?)</h1>', HTML, re.S).group(1)


def test_headline_matches_data():
    js = (ROOT / "site" / "data.js").read_text(encoding="utf-8")
    summary = json.loads(js[js.index("{"):js.rindex("}") + 1])["summary"]
    head = _headline()
    assert f"{-summary['cut']['life']['d0_4']['mean'] * 100:.2f}%" in head  # 落後大盤 1.66%
    assert f"{-summary['cut']['diff']['d0_4']['mean'] * 100:.2f}%" in head  # 比銀行型多落後 1.49%
    # 「不顯著」 and 「看不出差別」 stand only while no result passes both tests
    for d, g in (("cut", "life"), ("cut", "diff"), ("hike", "diff")):
        s = summary[d][g]
        assert not (s["d0_4"]["p"] < 0.05 and s["placebo_p"] < 0.05)


def test_headline_font_covers_headline():
    fonts = ROOT / "site" / "fonts"
    assert (fonts / "headline.woff2").exists()
    covered = (fonts / "headline-chars.txt").read_text(encoding="utf-8")
    assert set(_headline()) <= set(covered), "rerun tools/headline_font.py after changing the headline"


def test_close_cuts_are_a_pre_window_caveat_not_a_reason_the_tests_split():
    # From the trading calendar: 2008-09-26 → 10-09 and 2008-10-30 → 11-10 are 8 and 7 trading days apart,
    # so their 5-day windows share no day; only the later cut's 宣布前 5 天 holds the earlier cut's reaction
    why = HTML[HTML.index('id="why-split"'):HTML.index("<h3>穩健性檢查</h3>")]
    limits = HTML[HTML.index("<h3>限制</h3>"):]
    assert "重疊" not in why
    for day in ("2008-09-26", "2008-10-09", "2008-10-30", "2008-11-10"):
        assert day in limits


def test_footer_credits_the_author_and_links_the_code():
    footer = HTML[HTML.index("<footer>"):HTML.index("</footer>")]
    assert "droppey" in footer
    assert 'href="https://github.com/droppey/cbc-rates-financial-stocks"' in footer


def test_site_links_paper():
    assert 'href="cbc-rates-financial-stocks.pdf"' in HTML
    assert (ROOT / "site" / "cbc-rates-financial-stocks.pdf").stat().st_size > 50_000


def test_site_assumed_time_count_matches_data():
    js = (ROOT / "site" / "data.js").read_text(encoding="utf-8")
    events = json.loads(js[js.index("{"):js.rindex("}") + 1])["events"]
    n_assumed = sum(1 for e in events if e["assumed"])
    assert n_assumed == 37
    assert "38 次" not in HTML
    assert HTML.count(f"{n_assumed} 次") >= 2
