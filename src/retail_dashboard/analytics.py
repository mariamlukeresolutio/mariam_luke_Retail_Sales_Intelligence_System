from __future__ import annotations

from typing import Literal

import pandas as pd


def summarize(data: pd.DataFrame) -> dict[str, float | int]:
    """Calculate slice-level metrics from valid transaction lines."""
    order_revenue = data.groupby("InvoiceNo", observed=True)["Revenue"].sum()
    return {
        "revenue": float(data["Revenue"].sum()),
        "orders": int(data["InvoiceNo"].nunique()),
        "average_order_value": (
            float(order_revenue.mean()) if not order_revenue.empty else 0.0
        ),
        "units": int(data["Quantity"].sum()),
    }


def summarize_change(
    current: float | int,
    previous: float | int | None,
    *,
    higher_is_better: bool,
) -> tuple[str | None, Literal["normal", "inverse", "off"]]:
    """Return a period-over-period delta with zero explicitly rendered neutral."""
    if previous is None or previous == 0:
        return None, "off"

    change_pct = (current - previous) / previous * 100
    if round(change_pct, 1) == 0:
        return "0.0%", "off"

    is_positive = change_pct > 0
    delta_color: Literal["normal", "inverse"] = (
        "normal" if is_positive == higher_is_better else "inverse"
    )
    return f"{change_pct:+.1f}%", delta_color
