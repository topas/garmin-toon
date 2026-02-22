from pathlib import Path

import click

import json
from typing import Any

from garmin_toon.activities import list_activities, print_activities
from garmin_toon.auth import DEFAULT_TOKEN_DIR, create_client
from garmin_toon.nutrition import (
    get_nutrition_range,
    get_nutrition_raw,
    print_nutrition_meals,
    print_nutrition_summary,
)
from garmin_toon.weight import get_weight, print_weight


def print_raw(data: Any) -> None:
    print(json.dumps(data, indent=2, default=str))


@click.group()
@click.option(
    "-t",
    "--token-dir",
    type=click.Path(path_type=Path),
    default=DEFAULT_TOKEN_DIR,
    help="Path to token directory.",
)
@click.pass_context
def cli(ctx: click.Context, token_dir: Path) -> None:
    """Fetch and display Garmin Connect data.

    \b
    Authentication (checked in order):
      1. GARTH_TOKEN env var — base64 token string from `uvx garth login`
      2. Saved session in --token-dir (default: ~/.garminconnect)
      3. GARMIN_EMAIL + GARMIN_PASSWORD env vars (fresh login, saves session)

    \b
    Environment variables can be set in a .env file in the working directory:
      GARTH_TOKEN=eyJvYXV0aF90b2tlbi...
      GARMIN_EMAIL=you@example.com
      GARMIN_PASSWORD=your_password

    \b
    Quick start:
      $ uvx garth login          # interactive login, prints token
      $ echo 'GARTH_TOKEN=<token>' > .env
      $ garmin-toon activities
    """
    ctx.ensure_object(dict)
    ctx.obj["client"] = create_client(token_dir)


@cli.command()
@click.option("-n", "--limit", default=10, help="Number of activities to fetch.")
@click.option("-d", "--days", default=None, type=int, help="Limit to last N days.")
@click.option("--raw", is_flag=True, help="Dump raw API response for debugging.")
@click.pass_context
def activities(ctx: click.Context, limit: int, days: int | None, raw: bool) -> None:
    """List recent activities."""
    data = list_activities(ctx.obj["client"], limit=limit, days=days)
    if raw:
        print_raw(data)
    else:
        print_activities(data)


@cli.command()
@click.option("-d", "--days", default=30, help="Number of days of weight history.")
@click.option("--raw", is_flag=True, help="Dump raw API response for debugging.")
@click.pass_context
def weight(ctx: click.Context, days: int, raw: bool) -> None:
    """List body weight entries."""
    if raw:
        from garmin_toon.weight import get_weight_raw

        print_raw(get_weight_raw(ctx.obj["client"], days=days))
    else:
        data = get_weight(ctx.obj["client"], days=days)
        print_weight(data)


@cli.command()
@click.option("-d", "--days", default=10, help="Number of days of history.")
@click.option("--raw", is_flag=True, help="Dump raw API response for debugging.")
@click.pass_context
def nutrition(ctx: click.Context, days: int, raw: bool) -> None:
    """Show daily nutrition summary (calories + macros vs goals)."""
    data = get_nutrition_range(ctx.obj["client"], days=days)
    if raw:
        print_raw(data)
    else:
        print_nutrition_summary(data)


@cli.command(name="nutrition-meals")
@click.option("-d", "--days", default=10, help="Number of days of history.")
@click.option("--raw", is_flag=True, help="Dump raw API response for debugging.")
@click.pass_context
def nutrition_meals(ctx: click.Context, days: int, raw: bool) -> None:
    """Show per-meal breakdown with foods."""
    data = get_nutrition_range(ctx.obj["client"], days=days)
    if raw:
        print_raw(data)
    else:
        print_nutrition_meals(data)


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
