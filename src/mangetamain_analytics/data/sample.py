"""Synthetic sample: same files and schema as the Kaggle dataset, invented content.

Usage:
    DATA_DIR=folder python -m mangetamain_analytics.data.sample [--seed 42] [--no-effects]

Known effects are written into the data (``EFFECTS``): the tests check that the application finds
them. With ``--no-effects`` the generator writes the same kind of data without any effect: this is
the negative control. No row comes from the Kaggle dataset; identifiers start at 9,000,000, above
those of the real data.
"""

import argparse
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np

from mangetamain_analytics.data import config

N_RECIPES, N_RATINGS = 5_000, 30_000
FIRST_ID = 9_000_000
START, END = dt.date(1999, 1, 1), dt.date(2018, 12, 31)

# Monday to Sunday weights, then season weights: relative number of recipes per calendar day.
EFFECTS = {
    "weekday_weights": [1.6, 1.2, 1.1, 1.0, 0.9, 0.4, 0.8],
    "season_weights": {"Winter": 1.0, "Spring": 1.4, "Summer": 0.9, "Autumn": 0.9},
    "peak_year": 2010,
    "minutes_slope_per_year": -0.8,
    "steps_slope_per_year": 0.15,
    "extra_minutes": {"Autumn": 6.0, "Summer": -6.0},
    "extra_calories": {"Autumn": 60.0, "Summer": -60.0},
    "autumn_ingredient": "pumpkin",
    "weekend_ingredient": "maple syrup",
    "rising_ingredient": "olive oil",
    "falling_ingredient": "margarine",
    "summer_tag": "barbecue",
    "weekend_tag": "brunch",
    "summer_rating_bonus": 0.15,
}
NO_EFFECTS = {
    "weekday_weights": [1.0] * 7,
    "season_weights": dict.fromkeys(("Winter", "Spring", "Summer", "Autumn"), 1.0),
    "peak_year": None,
    "minutes_slope_per_year": 0.0,
    "steps_slope_per_year": 0.0,
    "extra_minutes": {},
    "extra_calories": {},
    "autumn_ingredient": None,
    "weekend_ingredient": None,
    "rising_ingredient": None,
    "falling_ingredient": None,
    "summer_tag": None,
    "weekend_tag": None,
    "summer_rating_bonus": 0.0,
}

# Some ingredients hold a comma or an apostrophe, as in the real data.
INGREDIENTS = [
    "salt", "butter", "sugar", "onion", "eggs", "water", "flour", "milk", "garlic cloves", "pepper",
    "carrots", "rice", "tomatoes", "cheddar cheese", "honey", "potatoes", "celery", "parsley",
    "chicken broth", "lemon, juice of", "confectioners' sugar", "oats", "spinach", "mushrooms",
]  # fmt: skip
TAGS = [
    "easy", "main-dish", "desserts", "vegetarian", "soups", "salads", "breads", "low-fat", "oven",
    "for-large-groups", "inexpensive", "kid-friendly", "side-dishes", "snacks",
]  # fmt: skip
VERBS = ["chop", "mix", "bake", "stir", "simmer", "season", "serve", "whisk"]


def _season(months: int) -> str:
    return ("Winter", "Spring", "Summer", "Autumn")[months % 12 // 3]


def _recipe_rows(rng: np.random.Generator, effects: dict) -> list[dict]:
    days = [START + dt.timedelta(days=i) for i in range((END - START).days + 1)]
    peak = effects["peak_year"]
    weights = np.array(
        [
            effects["weekday_weights"][day.weekday()]
            * effects["season_weights"][_season(day.month)]
            * (1.0 if peak is None else 0.4 + np.exp(-(((day.year - peak) / 4) ** 2)))
            for day in days
        ]
    )
    dates = rng.choice(len(days), size=N_RECIPES, p=weights / weights.sum())
    rows = []
    for i, index in enumerate(dates):
        date = days[index]
        season, weekend, age = _season(date.month), date.weekday() >= 5, date.year - 2008.5

        ingredients = list(rng.choice(INGREDIENTS, size=rng.integers(3, 13), replace=False))
        for key, probability in (
            ("autumn_ingredient", 0.30 if season == "Autumn" else 0.05),
            ("weekend_ingredient", 0.30 if weekend else 0.05),
            ("rising_ingredient", 0.30 + 0.025 * age),
            ("falling_ingredient", 0.30 - 0.025 * age),
        ):
            if effects[key] and rng.random() < probability:
                ingredients.append(effects[key])
        tags = ["preparation", *rng.choice(TAGS, size=rng.integers(2, 7), replace=False)]
        if effects["summer_tag"] and rng.random() < (0.30 if season == "Summer" else 0.04):
            tags.append(effects["summer_tag"])
        if effects["weekend_tag"] and rng.random() < (0.30 if weekend else 0.04):
            tags.append(effects["weekend_tag"])

        minutes = rng.normal(45 + effects["minutes_slope_per_year"] * age, 12)
        minutes = max(5, round(minutes + effects["extra_minutes"].get(season, 0)))
        n_steps = int(np.clip(round(rng.normal(9 + effects["steps_slope_per_year"] * age, 2.5)), 1, 30))
        calories = max(40, rng.normal(420 + effects["extra_calories"].get(season, 0), 90))
        nutrition = [round(float(calories), 1), *(float(x) for x in rng.integers(1, 60, size=6))]
        if i % 100 == 0:  # outlying durations, to be removed by the cleaning
            minutes = 0 if i % 200 == 0 else 5_000
        rows.append(
            {
                "name": "" if i == 1 else f"synthetic {ingredients[0]} recipe {i:05d}",
                "id": FIRST_ID + i,
                "minutes": minutes,
                "contributor_id": FIRST_ID + int(rng.integers(0, 500)),
                "submitted": date.isoformat(),
                "tags": repr([str(x) for x in tags]),
                "nutrition": repr(nutrition),
                "n_steps": n_steps,
                "steps": repr(
                    [f"{rng.choice(VERBS)} the {rng.choice(INGREDIENTS[:12])}" for _ in range(n_steps)]
                ),
                "description": "Synthetic recipe, generated for demonstration purposes.",
                "ingredients": repr([str(x) for x in ingredients]),
                "n_ingredients": len(ingredients),
            }
        )
    return rows


def _rating_rows(rng: np.random.Generator, effects: dict) -> list[dict]:
    """At least 105 usable ratings per month: the application drops months with fewer than 100."""
    months = [(year, m) for year in range(START.year, END.year + 1) for m in range(1, 13)]
    base = 110
    remaining = N_RATINGS - base * len(months)
    peak = effects["peak_year"]
    weights = np.array([1.0 if peak is None else np.exp(-(((year - peak) / 3) ** 2)) for year, _ in months])
    volumes = base + rng.multinomial(remaining, weights / weights.sum())
    rows = []
    for (year, m), volume in zip(months, volumes, strict=True):
        last_day = (dt.date(year + m // 12, m % 12 + 1, 1) - dt.timedelta(days=1)).day
        p5 = 0.72 + (effects["summer_rating_bonus"] if _season(m) == "Summer" else 0)
        other_p = (1 - p5) * np.array([0.06, 0.06, 0.18, 0.70])
        for k in range(volume):
            rating = int(rng.choice([1, 2, 3, 4, 5], p=[*other_p, p5]))
            rows.append(
                {
                    "user_id": FIRST_ID + int(rng.integers(0, 3_000)),
                    "recipe_id": FIRST_ID + int(rng.integers(0, N_RECIPES)),
                    "date": dt.date(year, m, int(rng.integers(1, last_day + 1))).isoformat(),
                    "rating": 0 if k % 50 == 0 else rating,  # 0 = comment without a rating, to be removed
                }
            )
    return rows


def _write(path: Path, rows: list[dict]) -> str:
    with path.open("w", newline="", encoding="utf-8") as f:
        output = csv.DictWriter(f, fieldnames=list(rows[0]))
        output.writeheader()
        output.writerows(rows)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_sample(folder: Path, seed: int = 42, with_effects: bool = True) -> dict:
    """Write both raw files and their marker into ``folder``. Returns the marker.

    Refuses to overwrite raw files that do not come from this generator.
    """
    folder.mkdir(parents=True, exist_ok=True)
    marker = folder / config.SYNTHETIC_MARKER
    existing = [n for n in (config.RAW_RECIPES, config.RAW_RATINGS) if (folder / n).exists()]
    if existing and not marker.is_file():
        raise FileExistsError(f"{folder} already holds real data: {', '.join(existing)}")
    effects = EFFECTS if with_effects else NO_EFFECTS
    rng = np.random.default_rng(seed)
    content = {
        "warning": "Synthetic data, unrelated to the Food.com dataset.",
        "seed": seed,
        "effects": effects,
        "sha256": {
            config.RAW_RECIPES: _write(folder / config.RAW_RECIPES, _recipe_rows(rng, effects)),
            config.RAW_RATINGS: _write(folder / config.RAW_RATINGS, _rating_rows(rng, effects)),
        },
    }
    marker.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return content


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description="Generate a synthetic sample.")
    parser.add_argument("--data-dir", type=Path, default=None, help="output folder (default: $DATA_DIR)")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--no-effects", action="store_true", help="negative control: no effect written")
    args = parser.parse_args()
    folder = args.data_dir or config.data_dir()
    try:
        make_sample(folder, args.seed, not args.no_effects)
    except FileExistsError as error:
        parser.exit(1, f"{error}\n")
    print(f"Synthetic sample written to {folder}")


if __name__ == "__main__":
    main()
