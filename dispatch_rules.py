"""Dispatch rule helpers for OHT scheduling."""

from __future__ import annotations

from typing import Callable

import pandas as pd


SUPPORTED_RULES = ("EDD", "SPT", "FCFS", "LPT")


def normalize_rule(rule: str) -> str:
    """Return a canonical dispatch rule name."""
    normalized = rule.strip().upper()
    if normalized not in SUPPORTED_RULES:
        raise ValueError(f"Unsupported dispatch rule: {rule}. Use one of {SUPPORTED_RULES}.")
    return normalized


def get_sort_columns(rule: str) -> tuple[list[str], list[bool]]:
    """Return sorting columns and ascending flags for a dispatch rule."""
    rule = normalize_rule(rule)

    if rule == "EDD":
        return ["需求到達時間", "可開始時間", "搬運時間", "任務"], [True, True, True, True]
    if rule == "SPT":
        return ["搬運時間", "需求到達時間", "可開始時間", "任務"], [True, True, True, True]
    if rule == "FCFS":
        return ["可開始時間", "需求到達時間", "搬運時間", "任務"], [True, True, True, True]
    if rule == "LPT":
        return ["搬運時間", "需求到達時間", "可開始時間", "任務"], [False, True, True, True]

    raise ValueError(f"Unsupported dispatch rule: {rule}")


def get_rule_key(rule: str) -> Callable[[pd.DataFrame], pd.DataFrame]:
    """Build a stable DataFrame sorter for the selected rule."""
    columns, ascending = get_sort_columns(rule)

    def sorter(tasks: pd.DataFrame) -> pd.DataFrame:
        return tasks.sort_values(by=columns, ascending=ascending, kind="mergesort")

    return sorter
