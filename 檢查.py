"""檢查.py — 一定要成立的事，寫成會自己執行的檢查（W12、W15）

執行：python 檢查.py（Colab 裡寫 !python 檢查.py）
全部成立 → 印出「全部檢查通過」；有一條不成立 → 停在那一行，印出 AssertionError 和說明。

規則：每抓到一次 AI 的錯，就在最下面加一行 assert，並寫進 AI錯誤紀錄.md。
不要只在提示詞加一句「下次不要…」——AI 換一次對話可能又忘了，assert 每次執行都在。
"""
from pathlib import Path
import pandas as pd

from 處理函式 import COL, tir
from glucose_analysis import hourly_summary, find_extremes
# 先找 data/ 底下，找不到就退一步找同層（相容不同目錄結構）

csv_path = Path("data/cgm_one_patient.csv")
if not csv_path.exists():
    csv_path = Path("cgm_one_patient.csv")

d = pd.read_csv(csv_path)
g = d[COL]

# ── 範例檢查（老師給的；題目或資料不同就改成你們的）
assert len(d) == 658, f"筆數應為 658，實際是 {len(d)}"

n_low = (g < 70).sum()
n_mid = g.between(70, 180).sum()
n_high = (g > 180).sum()
assert n_low + n_mid + n_high == len(g), "三類加起來不等於總筆數：70 或 180 被重複算或漏算"

assert tir(d) == 38.3, f"TIR 應為 38.3，實際是 {tir(d)}"
assert tir(d.head(0)) is None, "空資料應回傳 None（H3 空組）"

# ── 本組的檢查：每抓到一次 AI 的錯，就在這裡加一行（並寫進 AI錯誤紀錄.md 第幾行）
# 例：assert tir(d, 70, 140) < tir(d), "規格改成 70–140，TIR 應該變小"
extremes = find_extremes(hourly_summary(d).round(2))
assert extremes["min_glucose"] == 153.98, f"最低平均應為 153.98，實際是 {extremes['min_glucose']}"
print("全部檢查通過")
