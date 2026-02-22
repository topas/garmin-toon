# garmin-toon

CLI tool to fetch data (activities, nutrition - part of Garmin Connect+ and weight) from Garmin Connect and output it in [TOON](https://github.com/xaviviro/python-toon) format — a compact, token-efficient notation designed for LLMs.

## Installation

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone <repo-url> && cd garmin-toon
uv sync
```

## Authentication

Authentication is resolved in the following order:

1. **`GARTH_TOKEN`** env var — base64 token string
2. **Saved session** in `~/.garminconnect` (or custom `--token-dir`)
3. **`GARMIN_EMAIL` + `GARMIN_PASSWORD`** env vars — fresh login, session is saved for reuse

Set variables in a `.env` file in the project root:

```
GARTH_TOKEN=eyJvYXV0aF90b2tlbi...
```

or:

```
GARMIN_EMAIL=you@example.com
GARMIN_PASSWORD=your_password
```

### Generating a token

```bash
uvx garth login
```

This will prompt for credentials interactively and print a token string.

## Commands

### activities

List recent activities with duration, distance, tempo, HR, cadence, and HR zone breakdown.

```bash
uv run garmin-toon activities              # last 10 by count
uv run garmin-toon activities -n 20        # last 20 by count
uv run garmin-toon activities -d 7         # last 7 days
uv run garmin-toon activities --raw        # full JSON from API
```

| Option | Default | Description |
|--------|---------|-------------|
| `-n, --limit` | 10 | Number of activities to fetch |
| `-d, --days` | none | Limit to last N days (uses date range query) |
| `--raw` | off | Dump raw JSON |

**Fields:** name, start, duration, distance (km), tempo (/km), type, calories, averageHR, maxHR, avgCadence, maxCadence, hrZone1-5

### weight

List body weight entries.

```bash
uv run garmin-toon weight                  # last 30 days
uv run garmin-toon weight -d 90            # last 90 days
uv run garmin-toon weight --raw            # full JSON from API
```

| Option | Default | Description |
|--------|---------|-------------|
| `-d, --days` | 30 | Number of days of history |
| `--raw` | off | Dump raw JSON |

**Fields:** date, weight (kg), bmi, bodyFat, bodyWater, boneMass, muscleMass

### nutrition

Show daily nutrition summary — calories and macronutrients consumed vs goals.

```bash
uv run garmin-toon nutrition               # last 10 days
uv run garmin-toon nutrition -d 3          # last 3 days
uv run garmin-toon nutrition --raw         # full JSON from API
```

| Option | Default | Description |
|--------|---------|-------------|
| `-d, --days` | 10 | Number of days of history |
| `--raw` | off | Dump raw JSON |

**Fields:** date, calories, caloriesGoal, carbs, carbsGoal, fat, fatGoal, protein, proteinGoal

### nutrition-meals

Show per-meal breakdown with individual foods.

```bash
uv run garmin-toon nutrition-meals         # last 10 days
uv run garmin-toon nutrition-meals -d 1    # today only
uv run garmin-toon nutrition-meals --raw   # full JSON from API
```

| Option | Default | Description |
|--------|---------|-------------|
| `-d, --days` | 10 | Number of days of history |
| `--raw` | off | Dump raw JSON |

**Fields:** date, meal, calories, carbs, fat, protein, fiber, sugar, foods

## Development

```bash
uv run mypy src/garmin_toon      # type checking
```
