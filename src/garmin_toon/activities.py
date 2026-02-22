from datetime import date, timedelta
from typing import Any

from garminconnect import Garmin
from toon import encode


def _as_list(raw: object) -> list[dict[str, Any]]:
    assert isinstance(raw, list)
    return raw


def list_activities(
    client: Garmin, limit: int = 20, days: int | None = None
) -> list[dict[str, Any]]:
    if days is not None:
        start_date = (date.today() - timedelta(days=days)).isoformat()
        end_date = date.today().isoformat()
        return _as_list(
            client.get_activities_by_date(startdate=start_date, enddate=end_date)
        )
    return _as_list(client.get_activities(start=0, limit=limit))


def _format_duration(seconds: float | None) -> str | None:
    if seconds is None:
        return None
    total = int(seconds)
    h, remainder = divmod(total, 3600)
    m, s = divmod(remainder, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def _format_distance(meters: float | None) -> str | None:
    if meters is None:
        return None
    return f"{meters / 1000:.2f} km"


def _format_tempo(duration_s: float | None, distance_m: float | None) -> str | None:
    if not duration_s or not distance_m:
        return None
    km = distance_m / 1000
    secs_per_km = duration_s / km
    m, s = divmod(int(secs_per_km), 60)
    return f"{m}:{s:02d} /km"


def _extract(activity: dict[str, Any]) -> dict[str, Any]:
    duration = activity.get("duration")
    distance = activity.get("distance")

    return {
        "name": activity.get("activityName", ""),
        "start": activity.get("startTimeLocal", ""),
        "duration": _format_duration(duration),
        "distance": _format_distance(distance),
        "tempo": _format_tempo(duration, distance),
        "type": activity.get("activityType", {}).get("typeKey", ""),
        "calories": activity.get("calories"),
        "averageHR": activity.get("averageHR"),
        "maxHR": activity.get("maxHR"),
        "avgCadence": activity.get("averageRunningCadenceInStepsPerMinute"),
        "maxCadence": activity.get("maxRunningCadenceInStepsPerMinute"),
        "hrZone1": _format_duration(activity.get("hrTimeInZone_1")),
        "hrZone2": _format_duration(activity.get("hrTimeInZone_2")),
        "hrZone3": _format_duration(activity.get("hrTimeInZone_3")),
        "hrZone4": _format_duration(activity.get("hrTimeInZone_4")),
        "hrZone5": _format_duration(activity.get("hrTimeInZone_5")),
    }


def print_activities(activities: list[dict[str, Any]]) -> None:
    if not activities:
        print("No activities found.")
        return

    rows = [_extract(a) for a in activities]
    print(encode(rows))
