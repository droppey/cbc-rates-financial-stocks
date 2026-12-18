# 央行升息、降息之後，銀行股和壽險股怎麼反應？

事件研究：把 2002–2024 年中央銀行 42 次調整重貼現率前後的股價對齊，看銀行型和壽險型金控相對大盤怎麼動，升息和降息一不一樣。

**結果網站：<https://droppey.github.io/cbc-rates-financial-stocks/>**

## 結論

降息後 5 天，壽險型金控平均落後大盤 1.66%、比銀行型多落後 1.49 個百分點，方向是壽險較吃虧，但不顯著；升息前後，兩組看不出差別。

這裡說「顯著」，要 t 檢定和安慰劑檢定的 p 值都小於 0.05。降息的 5 天結果只有安慰劑檢定小於 0.05；兩種檢定為什麼不一致、比較相信哪一種，網站上有說明。

## 做法

- **事件**：重貼現率的 42 次調整（升息 27 次、降息 15 次）。宣布日期和時間逐筆查央行新聞稿和當天報導；收盤後宣布的，第 0 天是下一個交易日。
- **分組**：銀行型 7 檔（兆豐金、第一金、華南金、玉山金、永豐金、台新金、合庫金），壽險型 3 檔（國泰金、富邦金、新光金）。
- **異常報酬**：個股含息報酬減大盤含息報酬，組內每檔權重相同。看四段：宣布前 5 天、第 0 天、3 天、5 天。
- **檢定**：以事件為單位的 t 檢定；安慰劑檢定從沒有事件的交易日隨機抽 1,000 次。
- **穩健性**：排除 2008–2009 年的事件重算；逐檔看個股的平均。

方法、資料處理和限制的完整說明，在網站的「方法、資料與限制」一節。設計文件是 [`DESIGN.md`](DESIGN.md)，實作計畫是 [`PLAN.md`](PLAN.md)。

## 資料

| 資料 | 來源 |
|---|---|
| 歷次利率調整 | 中央銀行「重貼現率」表與各次新聞稿 |
| 個股日資料、除權息 | FinMind `TaiwanStockPrice`、`TaiwanStockDividendResult`（免金鑰） |
| 大盤 | FinMind 含息報酬指數 `TaiwanStockTotalReturnIndex`（2003 年起；2002 年的兩次事件改用加權指數） |
| 對帳 | 證交所 `STOCK_DAY`（2010 年以後，抽樣比對收盤價） |

資料截至 2024-06-30。原始資料不放進 repo（轉載授權不明）：`run.py` 會下載並快取在 `data/raw/`，repo 裡只有算好的結果 `site/data.js` 和事件表 `data/announcements.csv`。

Python 3.13 以後連證交所、央行網站會出現憑證錯誤（Missing Subject Key Identifier），所以程式把 `ssl` 的 `VERIFY_X509_STRICT` 旗標關掉；憑證鏈和網域照樣驗證。

## 論文

英文 working paper：[`site/cbc-rates-financial-stocks.pdf`](site/cbc-rates-financial-stocks.pdf)（[線上版](https://droppey.github.io/cbc-rates-financial-stocks/cbc-rates-financial-stocks.pdf)）。內容和網站是同一份結果，另外加上文獻、逐次事件表，以及事後補算的檢定力：降息只有 15 次，差距要到大約 2.9 個百分點，t 檢定才有八成機會測出來。

論文裡的數字全部從 `results/results.json` 讀進來（`run.py` 寫網站資料時同時寫出這份檔案；檢定力只放在這份檔案，網站資料不變），結論句旁邊有檢查，結果改變時編譯會失敗。只重編 PDF：

```bash
uv run python run.py paper
```

## 怎麼跑

需要 [uv](https://docs.astral.sh/uv/)。

```bash
uv sync                  # 安裝套件
uv run python run.py     # 抓資料、算結果，寫出 site/data.js、results/results.json、論文的圖和 PDF
uv run pytest            # 不連網的測試
uv run pytest -m live    # 連網的對帳測試：抽樣比對 FinMind 和證交所的收盤價
```

網站不需要伺服器，用瀏覽器直接打開 `site/index.html` 就能看。網站最上面那句結論用的字型只含這句話的字；改了結論，要重做字型子集（測試會提醒）：

```bash
uv run --no-project --with fonttools --with brotli python tools/headline_font.py <Noto Serif TC 可變字型檔的路徑>
```

## 檔案

- `study/`：下載與快取、事件表、含息報酬、事件研究與檢定、輸出網站資料
- `run.py`：跑完整個研究
- `paper/`：論文原稿（Typst）、參考文獻和圖；PDF 輸出到 `site/`
- `results/results.json`：論文讀的結果
- `site/`：結果網站，單一 HTML 加手寫 SVG 圖表，不連外部資源
- `tests/`：測試
- `data/announcements.csv`：每次調整的宣布日期、時間和新聞稿網址
- `tools/headline_font.py`：產生結論用的字型子集
- `site-design/`：網站的設計紀錄

## 授權

結論的字型是 Noto Serif TC 的子集，使用 SIL Open Font License 1.1，授權全文在 `site/fonts/OFL.txt`。
