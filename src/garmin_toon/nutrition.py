from datetime import date, timedelta
from typing import Any

from garminconnect import Garmin
from toon import encode

NUTRITION_PATH = "/nutrition-service/food/logs"


def get_nutrition_raw(
    client: Garmin,
    day: str | None = None,
) -> dict[str, Any]:
    day = day or date.today().isoformat()
    result = client.connectapi(f"{NUTRITION_PATH}/{day}")
    assert isinstance(result, dict)
    return result


def get_nutrition_range(
    client: Garmin,
    days: int = 10,
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    today = date.today()
    for i in range(days):
        day = (today - timedelta(days=i)).isoformat()
        data = get_nutrition_raw(client, day)
        results.append(data)
    return results


def _fmt(val: float | None) -> str | None:
    if val is None:
        return None
    return f"{val:.1f} g"


def _extract_daily(data: dict[str, Any]) -> dict[str, Any]:
    content: dict[str, Any] = data.get("dailyNutritionContent", {})
    goals: dict[str, Any] = data.get("dailyNutritionGoals", {})

    return {
        "date": data.get("mealDate", ""),
        "calories": content.get("calories"),
        "caloriesGoal": goals.get("adjustedCalories"),
        "carbs": _fmt(content.get("carbs")),
        "carbsGoal": _fmt(goals.get("adjustedCarbs")),
        "fat": _fmt(content.get("fat")),
        "fatGoal": _fmt(goals.get("adjustedFat")),
        "protein": _fmt(content.get("protein")),
        "proteinGoal": _fmt(goals.get("adjustedProtein")),
    }


def print_nutrition_summary(days_data: list[dict[str, Any]]) -> None:
    rows = [_extract_daily(d) for d in days_data]
    print(encode(rows))


def _extract_meal(meal_date: str, detail: dict[str, Any]) -> dict[str, Any]:
    meal: dict[str, Any] = detail.get("meal", {})
    content: dict[str, Any] = detail.get("mealNutritionContent", {})
    foods: list[dict[str, Any]] = detail.get("loggedFoods", [])

    food_names = [f.get("foodMetaData", {}).get("foodName", "") for f in foods]

    return {
        "date": meal_date,
        "meal": meal.get("mealName", ""),
        "calories": content.get("calories"),
        "carbs": _fmt(content.get("carbs")),
        "fat": _fmt(content.get("fat")),
        "protein": _fmt(content.get("protein")),
        "fiber": _fmt(content.get("fiber")),
        "sugar": _fmt(content.get("sugar")),
        "foods": ", ".join(food_names),
    }


def print_nutrition_meals(days_data: list[dict[str, Any]]) -> None:
    meals: list[dict[str, Any]] = []
    for data in days_data:
        meal_date = data.get("mealDate", "")
        for d in data.get("mealDetails", []):
            meals.append(_extract_meal(meal_date, d))
    if not meals:
        print("No meals found.")
        return
    print(encode(meals))
