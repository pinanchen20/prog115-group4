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
# 排除筆數：時間或血糖為空的列數應為 0（AI錯誤紀錄 第 3 列）
assert d[["時間", "血糖"]].isna().any(axis=1).sum() == 0, "原始資料不應有空的時間或血糖"

# T2 缺值測試：NaN 不計入平均，也不計入 n
f2 = pd.DataFrame({"時間": ["2025-01-01 08:00", "2025-01-01 08:15", "2025-01-01 08:30",
                           "2025-01-01 14:00", "2025-01-01 14:15"],
                   "血糖": [100, float("nan"), 200, 120, float("nan")]})
s2 = hourly_summary(f2)
assert s2.loc[8, "mean_glucose"] == 150 and s2.loc[8, "n"] == 2, "T2 缺值：8 時應為 150、n=2"
assert s2["n"].sum() == 3, "T2 缺值：有效筆數應為 3"

# T3 時間分組邊界測試：08:59 屬 8 時、09:00 屬 9 時
f3 = pd.DataFrame({"時間": ["2025-01-01 08:00", "2025-01-01 08:59",
                           "2025-01-01 09:00", "2025-01-01 09:59"],
                   "血糖": [100, 200, 180, 220]})
s3 = hourly_summary(f3)
assert s3.loc[8, "mean_glucose"] == 150 and s3.loc[8, "n"] == 2, "T3 邊界：08:59 應屬 8 時"
assert s3.loc[9, "mean_glucose"] == 200 and s3.loc[9, "n"] == 2, "T3 邊界：09:00 應屬 9 時"

# T4 空組測試：只有 8 時有資料，其餘 23 個時段 n=0
f4 = pd.DataFrame({"時間": ["2025-01-01 08:00", "2025-01-01 08:30"], "血糖": [100, 200]})
s4 = hourly_summary(f4)
assert len(s4) == 24 and (s4["n"] == 0).sum() == 23, "T4 空組：應有 24 列、23 列 n=0"
assert find_extremes(s4)["max_hours"] == [8], "T4 空組：最高時段應為 8 時"
print("全部檢查通過")

# AI 錯誤檢查 ： 長條圖文字是否重疊
fig = ax.figure
fig.canvas.draw()
renderer = fig.canvas.get_renderer()
texts = [ text for text in ax.texts
          if text.get_visible()]
for i in range(len(texts)):
    for j in range(i + 1, len(texts)):
 box1 = texts[i].get_window_extent(renderer)
 box2 = texts[j].get_window_extent(renderer)
assert not box1.overlaps(box2), (
            f"長條圖文字重疊："
            f"{texts[i].get_text()} 與 "
            f"{texts[j].get_text()}"  )
print("長條圖文字重疊檢查通過")

# AI 錯誤檢查 ： 目標範圍比例計算
valid_g = pd.to_numeric(g, errors="coerce")
valid_g = valid_g.dropna()
valid_g = valid_g[valid_g > 0]
total = len(valid_g)
assert total > 0, "沒有有效血糖資料"
in_range = valid_g.between(70, 180).sum()
ratio = in_range / total * 100
assert 0 <= ratio <= 100, "目標範圍比例超出合理範圍"
assert in_range <= total, "目標範圍內筆數超過總筆數"
print("目標範圍比例計算檢查通過")


