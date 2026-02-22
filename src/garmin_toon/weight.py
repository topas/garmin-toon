from datetime import date, timedelta
from typing import Any

from garminconnect import Garmin
from toon import encode


def get_weight_raw(
    client: Garmin,
    days: int = 30,
) -> dict[str, Any] | list[Any]:
    end = date.today().isoformat()
    start = (date.today() - timedelta(days=days)).isoformat()
    result = client.get_weigh_ins(start, end)
    return result


def get_weight(
    client: Garmin,
    days: int = 30,
) -> list[dict[str, Any]]:
    result = get_weight_raw(client, days)
    assert isinstance(result, dict)
    entries: list[dict[str, Any]] = result.get("dailyWeightSummaries", [])
    return entries


def _extract(summary: dict[str, Any]) -> dict[str, Any]:
    entry: dict[str, Any] = summary.get("latestWeight", {})
    weight_g = entry.get("weight")
    weight_kg = weight_g / 1000 if weight_g is not None else None

    return {
        "date": entry.get("calendarDate", ""),
        "weight": f"{weight_kg:.1f} kg" if weight_kg is not None else "",
        "bmi": entry.get("bmi"),
        "bodyFat": entry.get("bodyFat"),
        "bodyWater": entry.get("bodyWater"),
        "boneMass": entry.get("boneMass"),
        "muscleMass": entry.get("muscleMass"),
    }


def print_weight(entries: list[dict[str, Any]]) -> None:
    if not entries:
        print("No weight data found.")
        return

    rows = [_extract(e) for e in entries]
    print(encode(rows))
