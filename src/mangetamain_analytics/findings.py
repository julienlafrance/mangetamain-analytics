"""Writes ``docs/findings.md`` from the prepared data. Only those quoted from the 2025 version are typed.

Usage:
    DATA_DIR=folder python -m mangetamain_analytics.findings [--output docs/findings.md]

If ``RAW_interactions.csv`` is in the folder, the rating results are also computed on it.
"""

import argparse
from datetime import UTC, datetime
from pathlib import Path

import polars as pl

from mangetamain_analytics.analysis import ratings as rating_analysis
from mangetamain_analytics.analysis import seasons, trends, weekend
from mangetamain_analytics.analysis.statistics import SIGNIFICANCE, Regression, holm, kruskal_p
from mangetamain_analytics.analysis.summary import contributor_concentration, even_rate_p, summarise
from mangetamain_analytics.data import config, loaders
from mangetamain_analytics.data.preparation import clean_and_enrich_interactions, read_raw_interactions
from mangetamain_analytics.utils.formatting import format_p, format_rate

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_HEADER = ["Day", "Recipes", "Days in the period", "Recipes per day", "Gap to the average day"]
SEASON_HEADER = [
    "Season",
    "Recipes",
    "Days in the period",
    "Recipes per day",
    "Gap to the average day",
    "Mean duration (min)",
    "Mean calories (kcal)",
]
FULL_RATINGS = "RAW_interactions.csv"
MEASURES = {
    "minutes": ("Preparation time (min)", 2),
    "complexity_score": ("Complexity score", 3),
    "n_steps": ("Steps", 3),
    "n_ingredients": ("Ingredients", 3),
    "calories": ("Calories (kcal)", 1),
    "carb_pct": ("Carbs (% daily value)", 2),
    "total_fat_pct": ("Fat (% daily value)", 2),
    "protein_pct": ("Protein (% daily value)", 2),
    "sat_fat_pct": ("Saturated fat (% daily value)", 2),
    "sugar_pct": ("Sugar (% daily value)", 2),
    "sodium_pct": ("Sodium (% daily value)", 2),
}
MEDIANS = {
    "minutes_median": ("Median preparation time (min)", 2),
    "calories_median": ("Median calories (kcal)", 1),
    "carb_pct_median": ("Median carbs (% daily value)", 2),
}


def table(header: list[str], rows: list[list[str]]) -> str:
    """Markdown table."""
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def p_text(p_value: float) -> str:
    """Readable p-value."""
    return f"{p_value:.1e}" if p_value < 0.001 else f"{p_value:.3f}"


def largest_term_gap(recipes: pl.DataFrame, column: str) -> tuple[str, float]:
    """Term whose frequency differs most on weekends, in points."""
    largest = weekend.term_gaps(recipes, column).largest(1)
    return (largest["term"][0], largest["gap"][0]) if largest.height else ("none", 0.0)


def slope_text(fit: Regression) -> str:
    """Yearly slope of a monthly regression, with its p-value."""
    return f"{fit.slope * 12:+.4f} (p = {p_text(fit.p_value)})"


def trend_text(ratings: pl.DataFrame) -> str:
    """What the regression says of the monthly ratings, at the 5% level."""
    months = rating_analysis.usable_months(rating_analysis.monthly_ratings(ratings))
    fit = rating_analysis.monthly_statistics(months).trend
    if fit.p_value >= SIGNIFICANCE:
        return "no significant trend"
    return "a significant increase" if fit.slope > 0 else "a significant decrease"


def rating_column(ratings: pl.DataFrame) -> dict[str, str]:
    """Rating results for one file."""
    months = rating_analysis.monthly_ratings(ratings)
    usable = rating_analysis.usable_months(months)
    monthly = rating_analysis.monthly_statistics(usable)
    ranked = rating_analysis.ratings_by_season(ratings).sort("mean")
    worst, best = ranked.row(0, named=True), ranked.row(-1, named=True)
    return {
        "Ratings from 1 to 5": f"{ratings.height:,}",
        "Months with at least 100 ratings": f"{usable.height} of {months.height}",
        "Trend (points per year)": f"{monthly.trend.slope * 12:+.4f}",
        "Trend p-value": p_text(monthly.trend.p_value),
        "Trend weighted R²": f"{monthly.trend.r2:.3f}",
        "Same trend, equal weights": slope_text(monthly.slopes["equal"]),
        "Same trend, weights equal to the volume": slope_text(monthly.slopes["volume"]),
        "Correlation between a month and the next, trend removed": f"{monthly.neighbour_correlation:.2f}",
        "Weighted mean of the monthly means": f"{monthly.mean:.3f} ± {monthly.ci_half_width:.4f}",
        "Best and worst season": ", ".join(f"{s['season']} {s['mean']:.3f}" for s in (best, worst)),
    }


def render(folder: Path) -> str:
    """The whole document."""
    recipes, ratings = loaders.load_recipes_clean(folder), loaders.load_clean_interactions(folder)
    manifest = loaders.load_manifest(folder)
    source = manifest["rating_source"]
    files = {f"`{source}`" + (" (default)" if source == config.RAW_RATINGS else ""): rating_column(ratings)}
    found = [trend_text(ratings)]
    if (folder / FULL_RATINGS).is_file() and manifest["rating_source"] != FULL_RATINGS:
        full = clean_and_enrich_interactions(read_raw_interactions(folder / FULL_RATINGS))
        files[f"`{FULL_RATINGS}`"] = rating_column(full)
        found.append(trend_text(full))
    sections = [
        header_section(recipes, manifest),
        posting_section(recipes),
        years_section(recipes),
        weekend_section(recipes),
        ratings_section(files, found),
    ]
    if not manifest["synthetic"]:
        weighted_mean = next(iter(files.values()))["Weighted mean of the monthly means"]
        sections.append(original_section(recipes, weighted_mean))
    return "\n".join([*sections, limits_section(recipes)])


def header_section(recipes: pl.DataFrame, manifest: dict) -> str:
    """Title, sources and number of recipes."""
    title = "Findings on the synthetic sample" if manifest["synthetic"] else "Findings on the full dataset"
    sources = ", ".join(f"`{file}` `{digest[:12]}`" for file, digest in manifest["sources"].items())
    first, last = recipes["submitted"].min(), recipes["submitted"].max()
    cleaning = manifest["recipes"]
    steps, ingredients = (cleaning["thresholds"][c] for c in ("n_steps", "n_ingredients"))
    removed = {
        "Repeated identifier": cleaning["duplicates_removed"],
        "Preparation time outside 1 to 180 minutes": cleaning["minutes_out_of_bounds_removed"],
        f"Outside {steps['min']} to {steps['max']} steps or {ingredients['min']} to {ingredients['max']} "
        "ingredients": cleaning["steps_or_ingredients_out_of_bounds_removed"],
    }
    removed["No name, date, calories or ingredients"] = (
        cleaning["raw_rows"] - cleaning["rows_kept"] - sum(removed.values())
    )
    return f"""# {title}

*Generated on {datetime.now(UTC).date()} by `make findings DATA_DIR=<folder>`. Do not edit by hand.*

Sources (SHA-256, first 12 characters): {sources}.
The cleaning rules are in [data-preparation.md](data-preparation.md).

## Recipes kept

{manifest["recipes"]["raw_rows"]:,} raw recipes, {recipes.height:,} kept, posted between {first} and {last}.

{table(["Reason for removal", "Recipes"], [[reason, f"{count:,}"] for reason, count in removed.items()])}
"""


def posting_section(recipes: pl.DataFrame) -> str:
    """Peak year, recipes per calendar day by day of the week and by season."""
    years = summarise(recipes, "year")
    peak, last = years.sort("recipes").row(-1, named=True), years.row(-1, named=True)
    volume = weekend.daily_volume(recipes)
    day_rows = [
        [DAYS[weekday - 1], f"{count:,}", f"{days:,}", format_rate(rate), f"{gap:+.1f}%"]
        for weekday, count, days, rate, gap in volume.days.iter_rows()
    ]
    by_season = seasons.by_season(recipes)
    season_rows = [
        [
            season["season"],
            f"{season['recipes']:,}",
            f"{season['days']:,}",
            format_rate(season["per_day"]),
            f"{season['gap_pct']:+.1f}%",
            f"{season['minutes']:.1f}",
            f"{season['calories']:.0f}",
        ]
        for season in by_season.iter_rows(named=True)
    ]
    return f"""## When recipes are posted

The peak year is **{peak["year"]}** with {peak["recipes"]:,} recipes; {last["year"]} has {last["recipes"]:,}.

On average **{format_rate(volume.weekday)} recipes per weekday** against \
**{format_rate(volume.weekend)} per weekend day**, that is \
{volume.gap_pct:+.0f}% on weekends.
Chi-squared goodness-of-fit test against the calendar: p {format_p(volume.p_value)}.
The averages count every calendar day of the period, including days without any recipe.

{table(DAY_HEADER, day_rows)}

{table(SEASON_HEADER, season_rows)}

Same test for the four seasons: p {format_p(even_rate_p(by_season))}.
"""


def years_section(recipes: pl.DataFrame) -> str:
    """Yearly regressions."""
    labels = MEASURES | MEDIANS
    fits = trends.yearly_regressions(summarise(recipes, "year"), list(labels))
    rows = [
        [label, f"{fits[m].slope:+.{digits}f}", p_text(fits[m].p_value), f"{fits[m].r2:.2f}"]
        for m, (label, digits) in labels.items()
    ]
    return f"""## How recipes change over the years

Regressions on yearly values, each year weighted by its number of recipes.
Years are treated as independent, so these p-values are optimistic.

{table(["Measure", "Slope per year", "p-value", "Weighted R²"], rows)}

The cleaning keeps extreme values, which weigh on the averages: up to {recipes["calories"].max():,.0f} kcal,
for a median of {recipes["calories"].median():.0f}. Medians are less sensitive to them.

The complexity score is ln(1 + minutes) + steps + 0.5 × ingredients, a convention of this project.
"""


def weekend_section(recipes: pl.DataFrame) -> str:
    """Content of the recipes: weekdays against weekends."""
    results = [weekend.compare(recipes, measure) for measure in MEASURES]
    adjusted = holm([result.p_value for result in results])
    rows = []
    for (label, digits), result, adjusted_p in zip(MEASURES.values(), results, adjusted, strict=True):
        means = [f"{mean:.{digits}f}" for mean in (result.weekday, result.weekend)]
        rows.append([label, *means, f"{result.gap_pct:+.2f}%", p_text(result.p_value), p_text(adjusted_p)])
    ingredient, ingredient_gap = largest_term_gap(recipes, "ingredients")
    tag, tag_gap = largest_term_gap(recipes, "tags")
    return f"""## Weekdays against weekends

{table(["Measure", "Weekday", "Weekend", "Gap", "p-value (Welch's t-test)", "Adjusted p-value (Holm)"], rows)}

The adjusted p-values allow for the {len(rows)} tests of this table.

Largest frequency gaps, among terms found in at least 1% of recipes (average of weekdays and weekends)
and with p < 0.05 (Chi-squared): ingredient `{ingredient}` ({ingredient_gap:+.2f} points on weekends)
and tag `{tag}` ({tag_gap:+.2f} points).
"""


def ratings_section(files: dict[str, dict[str, str]], found: list[str]) -> str:
    """Rating results, one column per file; ``found`` says what the trend of each file is."""
    rows = [[result, *(column[result] for column in files.values())] for result in next(iter(files.values()))]
    comparison = ""
    if len(found) > 1:
        agreement = "The two files agree" if found[0] == found[1] else "**The two files disagree**"
        comparison = (
            f"{agreement}: at the 5% level, {found[0]} in the default file, which is a subset, "
            f"and\n{found[1]} in the complete one.\n"
        )
    return f"""## Ratings

{table(["Result", *files], rows)}

{comparison}
Each month is weighted by the square root of its number of ratings. This is a convention, so the table also
gives the trend for two other choices. Neighbouring months have similar averages: the p-values and the
interval allow for it up to {rating_analysis.MAX_LAG} months apart (Newey-West).
"""


def original_section(recipes: pl.DataFrame, weighted_mean: str) -> str:
    """Figures written in the original application, next to the same figures computed here."""
    volume, durations = weekend.daily_volume(recipes), weekend.compare(recipes, "minutes")
    tag, tag_gap = largest_term_gap(recipes, "tags")
    calories = dict(seasons.by_season(recipes).select("season", "calories").iter_rows())
    ingredients_p = kruskal_p(recipes, "n_ingredients", by="season")
    rows = [
        ["178,265 recipes analysed", f"{recipes.height:,}"],
        [
            "28,351 recipes per weekday, 29,156 per weekend day",
            f"{format_rate(volume.weekday)} and {format_rate(volume.weekend)} per calendar day",
        ],
        ['"+51% more on weekdays"', f"{(volume.weekday / volume.weekend - 1) * 100:+.0f}% on weekdays"],
        [
            "Duration 42.5 min on weekdays, 42.4 on weekends",
            f"{durations.weekday:.2f} and {durations.weekend:.2f}",
        ],
        ["Tag gaps below 0.5 points", f"up to {abs(tag_gap):.2f} points (`{tag}`)"],
        ["Autumn: 492 kcal", f"{calories['Autumn']:.0f} kcal"],
        ["Complexity by season: every p < 0.001", f"p = {p_text(ingredients_p)} for ingredients"],
    ]
    for column in ("ingredients", "tags"):
        distinct = trends.term_trends(recipes, column).distinct
        first, most = distinct.row(0, named=True), distinct.sort("terms").row(-1, named=True)
        rows.append(
            [
                f"Number of distinct {column} highest at the start",
                f"{first['terms']:,} in {first['year']}, highest in {most['year']} ({most['terms']:,})",
            ]
        )
    rows.append(["95% interval of the mean rating: ±0.0010", "±" + weighted_mean.split("± ")[1]])
    return f"""## Figures of the original version, recomputed

{table(["Written in the original application", "Recomputed here"], rows)}
"""


def limits_section(recipes: pl.DataFrame) -> str:
    """What the figures do not show."""
    years = summarise(recipes, "year")
    first, last = years.row(0, named=True), years.row(-1, named=True)
    contributors, top, same_day = contributor_concentration(recipes)
    return f"""## What these figures do not show

- The first and last years are incomplete: {first["recipes"]:,} recipes in {first["year"]}, \
{last["recipes"]:,} in {last["year"]}.
- The posting date is not the cooking date.
- The tests treat recipes as independent, but {top:.0f}% of them come from 1% of the {contributors:,}
  contributors, and {same_day:.0f}% were posted on the same day as another by the same person.
  The p-values are approximate.
- Only the adjusted p-values of the weekday and weekend averages allow for the number of tests. Elsewhere,
  an isolated p-value close to 0.05 proves little.
"""


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description="Write the findings computed from the prepared data.")
    parser.add_argument("--data-dir", type=Path, default=None, help="data folder (default: $DATA_DIR)")
    parser.add_argument("--output", type=Path, default=Path("docs/findings.md"))
    args = parser.parse_args()
    args.output.write_text(render(args.data_dir or config.data_dir()), encoding="utf-8")
    print(f"Written to {args.output}")


if __name__ == "__main__":
    main()
