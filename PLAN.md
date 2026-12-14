# 1-1 央行利率 × 金控股：實作計畫

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal：** 算出 2002–2024 年 42 次央行利率調整後，銀行型和壽險型金控相對大盤的反應，做成可以公開的靜態網站。

**Architecture：** Python 分成五個模組：下載與快取、事件表、報酬、事件研究、輸出，由 `run.py` 一次跑完，產生 `site/data.js`。`site/index.html` 是不用 build 的單頁網站，用 `<script src="data.js">` 讀資料，用手寫 SVG 畫圖。

**Tech Stack：** Python 3.12（uv 管理）、pandas、scipy、pytest；網站是純 HTML/CSS/JS，不用任何外部函式庫。

**Spec：** `DESIGN.md`（同資料夾）。資料來源的驗證結果見 `README.md`。

所有指令都在專案資料夾 `Work/1-1-cbc-rates-financial-stocks/` 裡執行。`uv` 已在 PATH 上（0.13.10），電腦上有 uv 管理的 Python 3.12.16。

## Global Constraints

- 事件：央行重貼現率表上 2002-01-01 以後的調整，一定是 42 筆（升 27、降 15）；每次事件權重相同，不依幅度換算。
- 銀行型 `["2886", "2892", "2880", "2884", "2890", "2887", "5880"]`；壽險型 `["2882", "2881", "2888"]`。
- 視窗：前 [−5, −1]、第 0 天、[0, +2]、[0, +4]；圖畫第 −5 到 +4 天。
- 組內只用整個 [−5, +4] 都有報酬的股票，等權平均。
- 安慰劑：避開每次事件第 0 天前後 10 個交易日，抽 1,000 次，亂數種子 20261214。
- 穩健性：排除第 0 天在 2008、2009 年的事件；每檔個股分開看。
- 大盤：含息報酬指數（2003-01-02 起），之前用加權指數（價格指數）。
- 連央行、證交所的 SSL context 要清掉 `ssl.VERIFY_X509_STRICT`，憑證鏈和網域照樣驗證。
- 只用免費資料，FinMind 不用金鑰；原始資料快取在 `data/raw/`，不進 git。
- 報酬一律存成小數（0.0123 代表 1.23%），網站上才轉成百分比。
- 網站：純靜態、沒有 build step、不從外部 URL 載入任何資源（不用 CDN）、`<html lang="zh-Hant">`、跟著 `prefers-color-scheme` 切換淺色深色、手機 390px 寬也好讀、每張圖都有文字摘要、資料用 `<script src="data.js">` 載入（不能用 fetch）。
- 不放任何個資。下載時的 User-Agent 用 `Mozilla/5.0`。
- 只做本機 git commit，不 push。

## Review Focus

1. 某檔股票在事件視窗裡有一天沒成交（停牌）：這次事件不計這檔，不能當成 0 報酬。→ Task 3 `test_gap_makes_two_returns_nan`、Task 4 `test_window_drops_stock_with_gap`
2. 除息（息）或除權（權）日落在視窗裡：用參考價調整，當天報酬接近 0。→ Task 3 兩個除權息測試
3. FinMind 回傳不是 success（流量限制）或是空資料：要報錯，而且不能寫入快取，否則之後每次都讀到壞資料。→ Task 1 `test_finmind_error_is_not_cached`、`test_finmind_empty_success_is_an_error`
4. 宣布日是假日，或週五收盤後宣布、下週一剛好休市：第 0 天是下一個交易日。→ Task 2 `test_day_zero_skips_weekend_and_holiday`
5. 直接在檔案總管雙擊 `site/index.html`（file://）也要正常顯示，因為 file:// 下 fetch 會被擋。→ Task 6 `test_site_loads_data_without_fetch` 加手動檢查

## 檔案

| 檔案 | 負責 |
|---|---|
| `pyproject.toml`、`.python-version`、`uv.lock`、`.gitignore` | 環境（Task 1） |
| `study/config.py` | 名單、日期、參數常數 |
| `study/net.py` | 下載、快取、SSL 設定、FinMind |
| `study/events.py` | 央行表格解析、事件表、第 0 天 |
| `data/announcements.csv` | 人工整理的 42 次宣布日期和時間（進 git） |
| `study/prices.py` | 股價、除權息、含息報酬、大盤、交易日 |
| `study/eventstudy.py` | 異常報酬、視窗、CAR、t 檢定、安慰劑 |
| `study/export.py` | 每次事件的結果、彙總、`data.js` |
| `run.py` | 一個指令跑完 |
| `site/index.html` | 網站（HTML、CSS、JS 都在裡面） |
| `site/data.js` | `run.py` 產生，進 git |
| `tests/…` | 每個模組各一個測試檔；`test_live.py` 預設跳過 |

---

### Task 1：專案骨架、下載和快取

**Files：**
- Create：`pyproject.toml`、`.python-version`、`.gitignore`、`study/__init__.py`、`study/config.py`、`study/net.py`
- Test：`tests/test_net.py`

**Interfaces：**
- Produces：
  - `study.config`：`ROOT = Path(__file__).resolve().parents[1]`、`RAW = ROOT / "data" / "raw"`、`BANK`、`LIFE`、`NAMES: dict[str, str]`（2886 兆豐金、2892 第一金、2880 華南金、2884 玉山金、2890 永豐金、2887 台新金、5880 合庫金、2882 國泰金、2881 富邦金、2888 新光金）、`DATA_START = "2002-01-01"`、`DATA_END = "2024-06-30"`、`SINCE = date(2002, 1, 1)`、`LO = -5`、`HI = 4`、`EXCLUDE_AROUND = 10`、`N_PLACEBO = 1000`、`SEED = 20261214`、`CRISIS_YEARS = (2008, 2009)`
  - `study.net`：`ssl_context() -> ssl.SSLContext`；`fetch_text(url: str, cache: Path) -> str`；`finmind(dataset: str, data_id: str, start: str, end: str) -> list[dict]`。下載一律經過 `_download(url: str) -> bytes`（測試用 monkeypatch 換掉）。

- [ ] **Step 1：建環境**

```bash
git init -b main
uv init --bare --python 3.12
uv python pin 3.12
uv add pandas scipy
uv add --dev pytest
```

在 `pyproject.toml` 加上：

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
markers = ["live: 需要連網"]
addopts = "-m 'not live'"
```

`.gitignore`：`data/raw/`、`.venv/`、`__pycache__/`、`.pytest_cache/`。

Run：`uv run python -c "import pandas, scipy; print('ok')"` → 印出 `ok`

- [ ] **Step 2：寫會失敗的測試** `tests/test_net.py`

```python
def test_fetch_text_uses_cache_without_network(tmp_path, monkeypatch):
    (tmp_path / "p.html").write_text("cached", encoding="utf-8")
    monkeypatch.setattr(net, "_download", lambda url: pytest.fail("network used"))
    assert net.fetch_text("https://x.invalid", tmp_path / "p.html") == "cached"

def test_fetch_text_downloads_once_then_caches(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(net, "_download", lambda url: calls.append(url) or "新".encode())
    cache = tmp_path / "sub" / "p.html"
    assert net.fetch_text("u", cache) == "新" and net.fetch_text("u", cache) == "新"
    assert calls == ["u"]

def test_finmind_error_is_not_cached(tmp_path, monkeypatch):
    monkeypatch.setattr(net, "RAW", tmp_path)
    monkeypatch.setattr(net, "_download", lambda url: b'{"msg": "upper limit", "status": 402}')
    with pytest.raises(RuntimeError):
        net.finmind("TaiwanStockPrice", "2882", "2002-01-01", "2024-06-30")
    assert list(tmp_path.iterdir()) == []

def test_finmind_empty_success_is_an_error(tmp_path, monkeypatch):
    # 同上，但回傳 b'{"msg": "success", "data": []}'，一樣 RuntimeError、不留快取

def test_finmind_returns_rows_and_caches(tmp_path, monkeypatch):
    # 回傳 {"msg": "success", "data": [{"date": "2002-01-02"}]}；第二次呼叫不再下載

def test_ssl_context_is_not_strict_but_verifies():
    ctx = net.ssl_context()
    assert not ctx.verify_flags & ssl.VERIFY_X509_STRICT
    assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname
```

- [ ] **Step 3：Run** `uv run pytest tests/test_net.py -v` → FAIL（`study.net` 不存在）

- [ ] **Step 4：實作 `study/config.py` 和 `study/net.py`**

`_download` 用 `urllib.request`，帶 `User-Agent: Mozilla/5.0`，timeout 60 秒，用 `ssl_context()`。快取用「先寫暫存檔再 `os.replace`」，下載中斷也不會留下半個檔。`finmind` 的網址是 `https://api.finmindtrade.com/api/v4/data?dataset=…&data_id=…&start_date=…&end_date=…`，快取檔是 `RAW / f"finmind_{dataset}_{data_id}_{start}_{end}.json"`。`msg` 不是 `success` 或 `data` 是空的就丟 `RuntimeError`（訊息帶上 `msg`），而且不寫快取。真的連網下載之前先 `time.sleep(1)`。

- [ ] **Step 5：Run** `uv run pytest tests/test_net.py -v` → 6 passed

- [ ] **Step 6：Commit**

```bash
git add .gitignore .python-version pyproject.toml uv.lock study tests README.md DESIGN.md PLAN.md
git commit -m "Set up project with cached downloads"
```

---

### Task 2：事件表

**Files：**
- Create：`study/events.py`、`data/announcements.csv`、`tests/fixtures/cbc_rates.html`
- Test：`tests/test_events.py`

**Interfaces：**
- Consumes：`net.fetch_text`、`config.RAW`、`config.ROOT`、`config.SINCE`
- Produces：
  - `CBC_URL = "https://www.cbc.gov.tw/tw/lp-640-1-1-60.html"`
  - `parse_rate_table(html: str) -> list[tuple[date, float]]`：(生效日, 重貼現率)，由舊到新；日期重複就丟 `ValueError`
  - `rate_changes(rows, since: date) -> pd.DataFrame`：欄位 `effective_date`（Timestamp）、`new_rate`、`change_pp`（取到小數 4 位）、`direction`（`"hike"`/`"cut"`）。變動是跟整張表的前一筆比，所以 2002 年第一筆是跟 2001 年的利率比
  - `day_zero(announce_date: date, announce_time: str, trading_days: pd.DatetimeIndex) -> pd.Timestamp`：`announce_time` 是 `"HH:MM"` 或 `""`。宣布日是交易日、而且時間有寫並早於 `"13:30"` → 當天；其他情況（包括時間空白）→ 宣布日之後的第一個交易日
  - `load_announcements(path: Path) -> pd.DataFrame`：欄位 `effective_date, announce_date, announce_time, session, source_url, note`
  - `build_events(changes, announcements, trading_days) -> pd.DataFrame`：在 `changes` 上加 `event_id`（生效日 `YYYY-MM-DD`）、`announce_date`、`announce_time`、`assumed`（時間空白就是 True）、`session`、`source_url`、`note`、`day0`。有任何一筆調整沒有對應的宣布資料，或 `day0` 不在 `trading_days` 裡，就丟 `ValueError`

- [ ] **Step 1：存央行表格當測試資料**

先寫 `CBC_URL`，然後：

```bash
uv run python -c "from study import net, events; from study.config import RAW; net.fetch_text(events.CBC_URL, RAW / 'cbc_rates.html')"
mkdir -p tests/fixtures && cp data/raw/cbc_rates.html tests/fixtures/cbc_rates.html
```

- [ ] **Step 2：整理 `data/announcements.csv`（42 筆）**

每一個生效日都去央行網站（www.cbc.gov.tw）找宣布那次調整的新聞稿（定期會議通常是「理監事聯席會議決議」），必要時用 WebSearch，網頁讀不到就用 web-fetch agent。每筆記下：`announce_date`；`announce_time`，只有新聞稿或當天報導寫明時間才填，不能用猜的；`session`（`定期`/`臨時`）；`source_url`；`note`。同一天有好幾份新聞稿，以宣布利率決定的那份為準。如果某一筆怎麼找都找不到新聞稿，先停下來，把是哪幾筆告訴使用者，不要自己編。

- [ ] **Step 3：寫會失敗的測試** `tests/test_events.py`

```python
FIX = Path(__file__).parent / "fixtures" / "cbc_rates.html"
TD = pd.bdate_range("2024-03-18", "2024-03-29").drop(pd.Timestamp("2024-03-25"))  # 3/25 當成休市

def test_parse_real_table():
    rows = events.parse_rate_table(FIX.read_text(encoding="utf-8"))
    assert len(rows) == 54
    assert rows[0] == (date(2000, 12, 29), 4.625) and rows[-1] == (date(2024, 3, 22), 2.0)

def test_rate_changes_since_2002():
    ch = events.rate_changes(events.parse_rate_table(FIX.read_text(encoding="utf-8")), date(2002, 1, 1))
    assert len(ch) == 42
    assert (ch.direction == "hike").sum() == 27 and (ch.direction == "cut").sum() == 15
    assert ch.change_pp.min() == -0.75 and ch.change_pp.max() == 0.25

def test_parse_rejects_duplicate_dates():
    # 同一列出現兩次的小段 HTML → ValueError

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
    # 兩筆調整、只有一筆宣布資料 → ValueError

def test_announcements_cover_all_42_with_sources():
    ch = events.rate_changes(events.parse_rate_table(FIX.read_text(encoding="utf-8")), date(2002, 1, 1))
    ann = events.load_announcements(ROOT / "data" / "announcements.csv")
    assert sorted(ann.effective_date) == sorted(ch.effective_date)
    assert ann.source_url.str.startswith("http").all()
    assert ann.session.isin(["定期", "臨時"]).all()
```

- [ ] **Step 4：Run** `uv run pytest tests/test_events.py -v` → FAIL

- [ ] **Step 5：實作 `study/events.py`**

表格解析照 README 試過的方法：抓每個 `<tr>` 的 `<td>`／`<th>`，第一格符合 `\d{4}/\d{1,2}/\d{1,2}` 的才算資料列，第二格是重貼現率。

- [ ] **Step 6：Run** `uv run pytest tests/test_events.py -v` → 9 passed

- [ ] **Step 7：Commit** `git add study/events.py data/announcements.csv tests && git commit -m "Build the rate-change event table"`

---

### Task 3：股價、含息報酬、大盤

**Files：**
- Create：`study/prices.py`
- Test：`tests/test_prices.py`、`tests/test_live.py`

**Interfaces：**
- Consumes：`net.finmind`、`net.fetch_text`、`config.DATA_START`、`config.DATA_END`
- Produces：
  - `trading_days() -> pd.DatetimeIndex`：FinMind `TaiwanStockPrice`、`data_id="TAIEX"` 在資料期間內的日期
  - `closes_frame(rows_by_id: dict[str, list[dict]], days) -> pd.DataFrame`：index 是 `days`，每檔一欄放收盤價；沒有資料或收盤價 ≤ 0 的放 NaN；不在 `days` 裡的日期丟掉
  - `after_price_frame(rows_by_id, days) -> pd.DataFrame`：除權息日放 `after_price`，其他日子放 NaN
  - `total_returns(closes, after) -> pd.DataFrame`：一般是 `close_t / close_{t-1} − 1`；除權息日是 `close_t / after_price_t − 1`；前一天或當天沒有收盤價就是 NaN
  - `market_returns_from(price_rows, tri_rows, days) -> pd.Series`：含息報酬指數（欄位 `price`）有前一天和當天的值就用它算，否則用加權指數（欄位 `close`）
  - `load_stock_returns(ids: list[str], days) -> pd.DataFrame`、`load_market_returns(days) -> pd.Series`：從 FinMind 抓資料（`TaiwanStockPrice`、`TaiwanStockDividendResult`、`TaiwanStockTotalReturnIndex`），再交給上面的純函式
  - `twse_close(stock_id: str, day: date) -> float`：證交所 `https://www.twse.com.tw/rwd/zh/afterTrading/STOCK_DAY?date=YYYYMM01&stockNo=…&response=json`，日期是民國年（`114/06/02`），收盤價在第 7 欄、數字帶逗號，只在對帳時用

- [ ] **Step 1：寫會失敗的測試** `tests/test_prices.py`

```python
D = pd.to_datetime(["2008-06-30", "2008-07-01", "2008-07-02", "2008-07-03"])
nan = float("nan")

def test_ex_dividend_day_uses_reference_price():  # 2882 在 2008-07-02 除息 2.5 元
    closes = pd.DataFrame({"2882": [63.0, 63.9, 61.4, 62.0]}, index=D)
    after = pd.DataFrame({"2882": [nan, nan, 61.4, nan]}, index=D)
    r = prices.total_returns(closes, after)
    assert r.loc["2008-07-02", "2882"] == pytest.approx(0.0)
    assert r.loc["2008-07-03", "2882"] == pytest.approx(62.0 / 61.4 - 1)

def test_ex_rights_day_uses_reference_price():  # 2008-07-30 除權：前一天 61.0、參考價 58.09、收盤 58.09
    # 同樣的寫法，當天報酬 == approx(0.0)

def test_gap_makes_two_returns_nan():
    closes = pd.DataFrame({"x": [10.0, nan, 11.0, 12.0]}, index=D)
    r = prices.total_returns(closes, closes * nan)
    assert r["x"].isna().tolist() == [True, True, True, False]

def test_closes_frame_drops_nonpositive_and_aligns_to_days():
    rows = {"x": [{"date": "2008-06-30", "close": 10.0}, {"date": "2008-07-02", "close": 0.0},
                  {"date": "2008-07-05", "close": 9.0}]}
    f = prices.closes_frame(rows, D)
    assert list(f.index) == list(D)
    assert f["x"].isna().tolist() == [False, True, True, True]

def test_market_returns_splice_price_then_total_return_index():
    days = pd.to_datetime(["2002-12-30", "2002-12-31", "2003-01-02", "2003-01-03"])
    price = [{"date": str(d.date()), "close": c} for d, c in zip(days, [100.0, 101.0, 102.0, 103.0])]
    tri = [{"date": "2003-01-02", "price": 200.0}, {"date": "2003-01-03", "price": 210.0}]
    m = prices.market_returns_from(price, tri, days)
    assert m.iloc[1] == pytest.approx(0.01)
    assert m.iloc[2] == pytest.approx(102 / 101 - 1)   # 含息指數第一天沒有前一天，用價格指數
    assert m.iloc[3] == pytest.approx(0.05)
```

`tests/test_live.py`（加上 `@pytest.mark.live`，平常不會跑）：

```python
@pytest.mark.live
def test_finmind_matches_twse_on_random_samples():
    # random.Random(20261214) 從 BANK + LIFE 和 2010-01-04 以後的交易日挑 5 組 (股票, 日期)；
    # 那天有收盤價的，FinMind 收盤價 == prices.twse_close(...)
```

- [ ] **Step 2：Run** `uv run pytest tests/test_prices.py -v` → FAIL

- [ ] **Step 3：實作 `study/prices.py`**

`total_returns` 的做法：把收盤價對齊交易日後，用 `pct_change(fill_method=None)`，再把除權息日換成 `close / after_price − 1`。

- [ ] **Step 4：Run** `uv run pytest tests/test_prices.py -v` → 5 passed

- [ ] **Step 5：用真的資料對帳** `uv run pytest -m live tests/test_live.py -v` → 1 passed。如果不一致，先停下來查，不要往下做。

- [ ] **Step 6：Commit** `git add study/prices.py tests && git commit -m "Add dividend-adjusted returns and market index"`

---

### Task 4：事件研究核心

**Files：**
- Create：`study/eventstudy.py`
- Test：`tests/test_eventstudy.py`

**Interfaces：**
- Consumes：`config.LO`、`HI`、`EXCLUDE_AROUND`、`N_PLACEBO`、`SEED`
- Produces：
  - `abnormal_returns(stock_ret: pd.DataFrame, mkt_ret: pd.Series) -> pd.DataFrame`
  - `event_window(ar, day0: pd.Timestamp, lo=LO, hi=HI) -> pd.DataFrame`：index 是相對天數 `lo..hi`（int）；只留整個視窗都沒有 NaN 的股票；`day0` 不在交易日裡，或視窗超出資料範圍，就丟 `ValueError`
  - `group_mean(window, members: list[str]) -> pd.Series`：組內有出現的股票取平均；一檔都沒有就回傳全是 NaN 的 Series
  - `window_cars(mean_ar: pd.Series) -> dict[str, float]`：`pre`（−5..−1）、`d0`（0）、`d0_2`（0..2）、`d0_4`（0..4）
  - `daily_car04(ar, members, lo=LO, hi=HI) -> pd.Series`：把每個交易日 d 都當成第 0 天，算組內（在 d 前後整個視窗都有資料的股票）`ar[d..d+4]` 加總的平均；沒有股票就是 NaN
  - `ttest(values) -> dict`：`mean`、`t`、`p`（雙尾，`scipy.stats.ttest_1samp`）、`n`；n < 2 時 `t`、`p` 是 NaN
  - `placebo_candidates(days, day0s, exclude=EXCLUDE_AROUND, lo=LO, hi=HI) -> pd.DatetimeIndex`：完整視窗在資料範圍內、而且離每個 `day0` 都超過 `exclude` 個交易日的日子
  - `placebo_p(series, real_days, candidates, n_iter=N_PLACEBO, seed=SEED) -> float`：先拿掉 `series` 是 NaN 的候選日，再從剩下的日子不放回地抽 `len(real_days)` 天，統計量是 `series` 在那些天的平均；`p = (1 + 隨機結果絕對值 ≥ 真實結果絕對值的次數) / (1 + n_iter)`

- [ ] **Step 1：寫會失敗的測試** `tests/test_eventstudy.py`，交易日用 `pd.bdate_range("2020-01-01", periods=40)`

```python
def test_abnormal_returns_subtract_market()            # 每一欄都減掉大盤
def test_event_window_relative_index_and_values()      # index == list(range(-5, 5))；第 0 列就是 day0 那天的值
def test_window_drops_stock_with_gap()                 # 某檔在 +2 是 NaN → 被拿掉，另一檔留著
def test_event_window_rejects_day0_near_edge()         # day0 = days[2] → ValueError
def test_group_mean_uses_available_members_and_nan_when_none()
def test_window_cars_sums():
    cars = eventstudy.window_cars(pd.Series([0.01] * 10, index=range(-5, 5)))
    assert cars == pytest.approx({"pre": 0.05, "d0": 0.01, "d0_2": 0.03, "d0_4": 0.05})
def test_daily_car04_matches_event_window():           # 任挑一天 d：兩條路算出來的 d0_4 要一樣
    assert eventstudy.daily_car04(ar, m)[d] == pytest.approx(
        eventstudy.window_cars(eventstudy.group_mean(eventstudy.event_window(ar, d), m))["d0_4"])
def test_placebo_candidates_exclude_neighbourhood()    # day0 = days[20] → days[10..30] 都不在；最前 5 天和最後 4 天也不在
def test_placebo_p_detects_planted_effect():           # series 平常是 0，真實那幾天是 1 → p == 1 / 201（n_iter=200）
def test_placebo_p_is_reproducible()                   # 同一個 seed 跑兩次結果一樣
def test_ttest_known_values():
    r = eventstudy.ttest([1.0, 2.0, 3.0])
    assert r["mean"] == 2.0 and r["n"] == 3
    assert r["t"] == pytest.approx(3.4641, abs=1e-4) and r["p"] == pytest.approx(0.0742, abs=1e-3)
```

- [ ] **Step 2：Run** `uv run pytest tests/test_eventstudy.py -v` → FAIL

- [ ] **Step 3：實作 `study/eventstudy.py`**

`daily_car04` 用整張表一起算：每檔股票「視窗裡有幾天有資料」用長度 10 的 rolling count，往後 5 天的加總用 rolling sum 再 shift。不要對每一天跑迴圈。

- [ ] **Step 4：Run** `uv run pytest tests/test_eventstudy.py -v` → 11 passed

- [ ] **Step 5：Commit** `git add study/eventstudy.py tests && git commit -m "Add event-study core and placebo test"`

---

### Task 5：組合結果、輸出 `data.js`、一鍵執行

**Files：**
- Create：`study/export.py`、`run.py`、`site/data.js`（產生出來的）
- Test：`tests/test_export.py`

**Interfaces：**
- Consumes：Task 1–4 全部
- Produces：
  - `per_event_results(ar, ev) -> pd.DataFrame`：每次事件 × `group`（`bank`、`life`、`diff`）一列，欄位 `event_id, direction, day0, group, pre, d0, d0_2, d0_4, path`。`path` 是第 −5 到 +4 天累積平均異常報酬（10 個數）；`diff` 是逐日「壽險型 − 銀行型」
  - `per_stock_results(ar, ev, ids) -> pd.DataFrame`：每次事件 × 每檔有完整視窗的股票一列，欄位 `event_id, direction, stock, d0_4`
  - `summary_block(per_event, placebo: dict | None) -> dict`：`{direction: {group: {window: {"mean", "t", "p", "n"}, "placebo_p": float | None}}}`；`placebo` 的 key 是 `(direction, group)`
  - `drilldown(stock_ret, mkt_ret, day0, ids) -> dict`：`{"market": [10], "stocks": {id: [10]}}`，第 −5 到 +4 天的累積含息報酬（第 −5 天的值就是那天的報酬），沒有完整資料的股票不放
  - `clean(obj)`：把 NaN 換成 `None`，數值四捨五入到小數 6 位
  - `write_data_js(payload: dict, path: Path) -> None`：寫成 `window.STUDY = <json>;\n`，`ensure_ascii=False`、`allow_nan=False`

`site/data.js` 的資料格式（Task 6 照這個讀）：

```
window.STUDY = {
  "data_through": "2024-06-30",
  "meta": {"n_events": 42, "n_hike": 27, "n_cut": 15, "rel_days": [-5, …, 4],
           "names": {…}, "bank": […], "life": […],
           "price_index_events": ["2002-06-28", "2002-11-12"]},   // 視窗碰到 2003-01-02 以前的事件
  "summary": {"hike": {"bank": {"pre": {"mean","t","p","n"}, "d0": …, "d0_2": …, "d0_4": …, "placebo_p": …},
                       "life": {…}, "diff": {…}},
              "cut": {…}},
  "robust": {"ex_crisis": {跟 summary 一樣的格式，placebo_p 是 null},
             "per_stock": {"hike": {"2882": {"mean", "n"}, …}, "cut": {…}}},
  "paths": {"hike": {"bank": [10], "life": [10]}, "cut": {…}},
  "events": [{"id", "effective_date", "announce_date", "announce_time", "assumed", "session",
              "source_url", "note", "day0", "new_rate", "change_pp", "direction",
              "bank": {"pre","d0","d0_2","d0_4"}, "life": {…},
              "market_path": [10], "stock_paths": {"2882": [10], …}}]
}
```

`run.py` 的流程：央行表格 → `rate_changes` → `trading_days` → `build_events` → 個股和大盤報酬 → `abnormal_returns` → `per_event_results`、`per_stock_results` → 用 `daily_car04` 算銀行型、壽險型和兩者相減的三條序列，搭配 `placebo_candidates` 算每個方向、每一組的 `placebo_p` → `summary_block`（全部事件，以及排除 `CRISIS_YEARS` 的事件）→ `per_stock_results` 依方向和股票算平均和筆數，放進 `robust.per_stock` → 每次事件的 `drilldown` → `clean` → `write_data_js(ROOT / "site" / "data.js")`。最後在終端機印出：升息和降息各自的三組 `d0_4` 平均、t 檢定 p、安慰劑 p。

- [ ] **Step 1：寫會失敗的測試** `tests/test_export.py`

```python
def test_write_data_js_is_valid_assignment(tmp_path):
    export.write_data_js(export.clean({"a": float("nan"), "b": 0.1234567}), tmp_path / "d.js")
    text = (tmp_path / "d.js").read_text(encoding="utf-8")
    assert text.startswith("window.STUDY = ") and text.rstrip().endswith(";")
    assert json.loads(text[len("window.STUDY = "):].rstrip().rstrip(";")) == {"a": None, "b": 0.123457}

def test_per_event_results_has_three_groups_and_diff()   # 小資料、兩次事件 → 6 列；diff 的 d0_4 == life − bank
def test_summary_block_counts_events_per_direction()     # 3 次升息 → n == 3
def test_drilldown_is_cumulative()                       # 報酬 [0.1, 0.1, …] → [0.1, 0.21, …]

def load_study(path):
    text = path.read_text(encoding="utf-8")
    return json.loads(text[len("window.STUDY = "):].rstrip().rstrip(";"))

def test_generated_data_js_matches_spec():               # 讀真的 site/data.js
    s = load_study(ROOT / "site" / "data.js")
    assert (s["meta"]["n_events"], s["meta"]["n_hike"], s["meta"]["n_cut"]) == (42, 27, 15)
    assert len(s["events"]) == 42
    assert all(len(e["market_path"]) == 10 and e["bank"]["d0_4"] is not None
               and e["life"]["d0_4"] is not None for e in s["events"])
    assert all(len(s["paths"][d][g]) == 10 for d in ("hike", "cut") for g in ("bank", "life"))
```

- [ ] **Step 2：Run** `uv run pytest tests/test_export.py -v` → FAIL

- [ ] **Step 3：實作 `study/export.py` 和 `run.py`**

- [ ] **Step 4：跑全部** `uv run python run.py` → 印出六組 `d0_4`，最後一行 `wrote site/data.js`

- [ ] **Step 5：確認結果可以重現** 記下 `sha256sum site/data.js`，再跑一次 `uv run python run.py`，兩次的雜湊值要一樣（亂數種子固定，也沒有放今天的日期）

- [ ] **Step 6：Run** `uv run pytest -v` → 全部通過

- [ ] **Step 7：Commit** `git add study/export.py run.py site/data.js tests && git commit -m "Run the full study and export site data"`

---

### Task 6：網站

**Files：**
- Create：`site/index.html`
- Test：`tests/test_site.py`

**Interfaces：**
- Consumes：`window.STUDY`（Task 5 的格式）

- [ ] **Step 1：先讀規範**

寫圖之前先載入 `dataviz` skill。頁面設計用 `impeccable` skill。注意：專案根目錄的 `DESIGN.md` 是這份計畫的規格，不能被覆蓋；impeccable 要寫自己的設計檔時，放在 `site-design/` 資料夾。

- [ ] **Step 2：寫會失敗的測試** `tests/test_site.py`

```python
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
```

- [ ] **Step 3：Run** `uv run pytest tests/test_site.py -v` → FAIL

- [ ] **Step 4：實作 `site/index.html`**

照 DESIGN.md 第 8 節的版面，由上到下：

1. 一句話結論：先放 `<!-- HEADLINE -->`，Task 7 再換掉。
2. 升息、降息各一張折線圖：x 軸第 −5 到 +4 天，第 0 天畫一條直線，再畫一條 0 的基準線；銀行型和壽險型兩條線，直接在線尾標名稱。圖下面用 `STUDY.summary` 自動產生一段文字摘要（5 天 CAR 的平均、t 檢定 p、安慰劑 p）。
3. 重點數字表：兩個方向 × 三組（`diff` 寫成「壽險型 − 銀行型」）× 四個視窗。
4. 事件列表：日期、升或降、幅度、兩組的 5 天 CAR。點一列就展開那次事件各股和大盤的走勢圖，`assumed` 的事件加註「宣布時間為推定」。
5. 方法、資料、限制：用白話寫，連結到央行、FinMind、證交所；要寫 2002 年兩次事件用的是價格指數；排除金融海嘯的結果和個股結果也放在這裡；限制要涵蓋事件少而且集中、沒有區分意料中和意外、同一天可能有其他新聞、金控業務組成會變、日資料看不到宣布當下。

數字一律顯示成百分比，帶正負號、小數 2 位，負號用「−」。

- [ ] **Step 5：Run** `uv run pytest tests/test_site.py -v` → 5 passed

- [ ] **Step 6：在瀏覽器看**

`uv run python -m http.server 8000 -d site`，用 Chrome 開 `http://localhost:8000`：淺色、深色、寬 390px 都要能讀，console 沒有錯誤；點兩、三列事件，確認走勢圖會出現。再直接開 `file:///C:/Users/Droppey/Desktop/Work/1-1-cbc-rates-financial-stocks/site/index.html`，圖也要正常出現。

- [ ] **Step 7：Commit** `git add site/index.html tests/test_site.py && git commit -m "Add the results website"`

---

### Task 7：結論文字、README、最後檢查

**Files：**
- Modify：`site/index.html`（換掉 `<!-- HEADLINE -->`）、`README.md`
- Test：`tests/test_site.py`

- [ ] **Step 1：起草結論**

根據 `run.py` 印出的結果，寫一句結論，加最多 3 個支持它的數字。數字要跟 `data.js` 一致。只有 t 檢定和安慰劑檢定的 p 都小於 0.05，才能說「明顯」；其他情況要寫成「方向是……，但不顯著」或「看不出差別」。

- [ ] **Step 2：拿給使用者確認**（停下來等回覆）

- [ ] **Step 3：寫會失敗的測試**

```python
def test_headline_filled():
    assert "<!-- HEADLINE -->" not in HTML
```

Run：`uv run pytest tests/test_site.py::test_headline_filled -v` → FAIL

- [ ] **Step 4：把確認過的結論放進 `site/index.html`**

Run：`uv run pytest -v` → 全部通過

- [ ] **Step 5：更新 README**

把狀態改成「核心完成」，加上「怎麼跑」：`uv sync`、`uv run python run.py`、`uv run pytest`、`uv run pytest -m live`，再加一行結果摘要。

- [ ] **Step 6：Commit** `git add -A && git commit -m "Add headline and run instructions"`（先 `git status` 確認沒有 `data/raw/`）

---

## 這份計畫不做的事

- 用市場模型重算（DESIGN.md 列為可選）：核心做完再決定。
- 公開到 GitHub、開 GitHub Pages：要等使用者同意。
