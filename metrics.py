"""Performance metrics for OHT schedules."""

from __future__ import annotations

import pandas as pd


def calculate_metrics(schedule: pd.DataFrame, rule: str) -> dict:
    """Calculate performance indicators for one schedule."""
    if schedule.empty:
        return {
            "派工規則": rule,
            "總完成時間 Makespan": 0,
            "總延遲時間 Total Tardiness": 0,
            "平均延遲時間 Average Tardiness": 0,
            "最大延遲時間 Maximum Tardiness": 0,
            "延遲任務數 Number of Tardy Jobs": 0,
            "平均完成時間 Average Completion Time": 0,
        }

    tardiness = schedule["延遲時間"]
    completion = schedule["結束時間"]
    return {
        "派工規則": rule,
        "總完成時間 Makespan": completion.max(),
        "總延遲時間 Total Tardiness": tardiness.sum(),
        "平均延遲時間 Average Tardiness": tardiness.mean(),
        "最大延遲時間 Maximum Tardiness": tardiness.max(),
        "延遲任務數 Number of Tardy Jobs": int((tardiness > 0).sum()),
        "平均完成時間 Average Completion Time": completion.mean(),
    }


def build_comparison_table(schedules: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Build a comparison table for all dispatch rules."""
    rows = [calculate_metrics(schedule, rule) for rule, schedule in schedules.items()]
    return pd.DataFrame(rows)
