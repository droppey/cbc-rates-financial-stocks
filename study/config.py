"""Constants shared by the whole study: who is in each group, which dates, which windows."""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

BANK = ["2886", "2892", "2880", "2884", "2890", "2887", "5880"]
LIFE = ["2882", "2881", "2888"]
NAMES = {
    "2886": "兆豐金", "2892": "第一金", "2880": "華南金", "2884": "玉山金",
    "2890": "永豐金", "2887": "台新金", "5880": "合庫金",
    "2882": "國泰金", "2881": "富邦金", "2888": "新光金",
}

DATA_START = "2002-01-01"
DATA_END = "2024-06-30"
SINCE = date(2002, 1, 1)

LO, HI = -5, 4          # event window in trading days around day 0
EXCLUDE_AROUND = 10     # placebo days stay this many trading days away from every event
N_PLACEBO = 1000
SEED = 20261214
CRISIS_YEARS = (2008, 2009)

PAPER = ROOT / "paper"
RESULTS_JSON = ROOT / "results" / "results.json"
PDF = ROOT / "site" / "cbc-rates-financial-stocks.pdf"
PDF_TIMESTAMP = 1797465600    # 2026-12-17 00:00 UTC, so the PDF bytes do not change between runs
POWER_EFFECTS = (0.01, 0.02, 0.03)   # life minus bank, d0_4; fixed before computing power
