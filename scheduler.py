"""Core OHT scheduling logic."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from dispatch_rules import get_rule_key, normalize_rule


REQUIRED_COLUMNS = ["任務", "LOT", "可開始時間", "搬運時間", "需求到達時間"]


@dataclass
class OHTState:
    """Runtime state for one OHT."""

    name: str
    available_time: float = 0.0


def validate_tasks(tasks: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize task input data."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in tasks.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    normalized = tasks[REQUIRED_COLUMNS].copy()
    for column in ["可開始時間", "搬運時間", "需求到達時間"]:
        normalized[column] = pd.to_numeric(normalized[column], errors="coerce")

    invalid_rows = normalized[normalized[["可開始時間", "搬運時間", "需求到達時間"]].isna().any(axis=1)]
    if not invalid_rows.empty:
        raise ValueError(
            "Some time fields could not be converted to numbers. "
            f"Please review rows: {invalid_rows.index.tolist()}"
        )

    if (normalized["搬運時間"] < 0).any():
        raise ValueError("搬運時間 must be greater than or equal to 0.")

    normalized["任務"] = normalized["任務"].astype(str).str.strip()
    normalized["LOT"] = normalized["LOT"].astype(str).str.strip()
    return normalized.reset_index(drop=True)


def schedule_tasks(tasks: pd.DataFrame, oht_count: int, rule: str) -> pd.DataFrame:
    """Schedule tasks by the selected dispatching rule."""
    if oht_count <= 0:
        raise ValueError("oht_count must be greater than 0.")

    rule = normalize_rule(rule)
    remaining = validate_tasks(tasks)
    sorter = get_rule_key(rule)
    oht_states = [OHTState(name=f"OHT {index}") for index in range(1, oht_count + 1)]
    schedule_rows: list[dict] = []
    sequence = 1

    while not remaining.empty:
        oht = min(oht_states, key=lambda item: (item.available_time, item.name))
        executable = remaining[remaining["可開始時間"] <= oht.available_time]

        if executable.empty:
            next_start_time = remaining["可開始時間"].min()
            oht.available_time = max(oht.available_time, float(next_start_time))
            executable = remaining[remaining["可開始時間"] <= oht.available_time]

        selected_index = sorter(executable).index[0]
        selected = remaining.loc[selected_index]

        start_time = max(oht.available_time, float(selected["可開始時間"]))
        processing_time = float(selected["搬運時間"])
        finish_time = start_time + processing_time
        due_time = float(selected["需求到達時間"])
        tardiness = max(0.0, finish_time - due_time)

        schedule_rows.append(
            {
                "順序": sequence,
                "任務": selected["任務"],
                "LOT": selected["LOT"],
                "OHT": oht.name,
                "派工規則": rule,
                "起始時間": start_time,
                "搬運時間": processing_time,
                "結束時間": finish_time,
                "需求到達時間": due_time,
                "延遲時間": tardiness,
            }
        )

        oht.available_time = finish_time
        remaining = remaining.drop(index=selected_index)
        sequence += 1

    return pd.DataFrame(schedule_rows)


def run_all_rules(tasks: pd.DataFrame, oht_count: int, rules: list[str]) -> dict[str, pd.DataFrame]:
    """Run scheduling for every requested dispatch rule."""
    return {normalize_rule(rule): schedule_tasks(tasks, oht_count, rule) for rule in rules}
