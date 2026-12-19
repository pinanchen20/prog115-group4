
import pandas as pd

# 建立24小時摘要表
def hourly_summary(frame):

    data = frame.copy()

    data["時間"] = pd.to_datetime(data["時間"])

    data["hour"] = data["時間"].dt.hour

    result = data.groupby("hour")["血糖"].agg(
        mean_glucose="mean",
        n="count",
        std_glucose="std"
    )

    result = result.reindex(range(24))

    result["n"] = result["n"].fillna(0).astype(int)

    return result


# 找出最高及最低平均血糖時段
def find_extremes(summary):

    valid = summary.dropna(subset=["mean_glucose"])

    if valid.empty:
        return None

    max_glucose = valid["mean_glucose"].max()
    min_glucose = valid["mean_glucose"].min()

    max_hours = valid[
        valid["mean_glucose"] == max_glucose
    ].index.tolist()

    min_hours = valid[
        valid["mean_glucose"] == min_glucose
    ].index.tolist()

    return {
        "max_glucose": max_glucose,
        "min_glucose": min_glucose,
        "max_hours": max_hours,
        "min_hours": min_hours,
        "difference": max_glucose - min_glucose
    }
