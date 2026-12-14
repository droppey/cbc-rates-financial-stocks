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
