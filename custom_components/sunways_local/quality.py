"""Strict normalization helpers for local inverter values."""

import math
from collections.abc import Mapping
from datetime import datetime
from typing import Any


def valid_value(value: Any) -> Any:
    """Return a HA-safe value without manufacturing false zeroes."""
    if value is None:
        return None
    if isinstance(value, str):
        return value if value.strip() else None
    if isinstance(value, bool | datetime):
        return value
    if isinstance(value, int | float):
        try:
            return value if math.isfinite(value) else None
        except OverflowError:
            return None
    return None


def normalize_runtime(raw: Mapping[str, Any], supported_ids: set[str]) -> dict[str, Any]:
    """Keep partial readings, but fail a poll with no usable supported value."""
    if not isinstance(raw, Mapping):
        raise ValueError("Unexpected inverter response format")
    readings = {key: valid_value(value) for key, value in raw.items() if key in supported_ids}
    if not any(value is not None for value in readings.values()):
        raise ValueError("No supported readings available")
    return readings

