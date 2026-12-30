# Data preparation

```bash
uv run prepare_data --data-dir <folder>
```

The command reads the raw files in `<folder>` and writes the results next to them. Running it twice on the same
files gives the same Parquet files, byte for byte.

## Recipes

Rules are applied in this order to `RAW_recipes.csv`:

1. drop repeated `id` values, keeping the first row;
2. keep recipes that take from 1 to 180 minutes;
3. keep recipes whose number of steps and number of ingredients both lie between the 2.5% and 97.5% quantiles,
   computed after rule 2, bounds included;
4. drop rows without a name or a valid date;
5. drop rows with missing or negative calories, or without ingredients.

Calories and nutrients have no upper limit, so a few extreme values weigh on their averages.

Derived columns:

| Column | Definition |
|---|---|
| `year`, `month`, `weekday` | From the posting date; Monday is 1 and Sunday is 7 |
| `is_weekend` | 1 on Saturday and Sunday, 0 otherwise |
| `season` | Winter: December to February; Spring: March to May; Summer: June to August; Autumn: September to November |
| `calories`, `total_fat_pct`, `sugar_pct`, `sodium_pct`, `protein_pct`, `sat_fat_pct`, `carb_pct` | The seven values of the `nutrition` list; percentages are shares of the daily value |
| `complexity_score` | ln(1 + minutes) + number of steps + 0.5 × number of ingredients |

The `tags`, `ingredients` and `steps` columns hold Python lists written as text. They are parsed as such:
splitting on commas would cut "lemon, juice of" into two ingredients.

## Ratings

From the ratings file, the command keeps dated ratings from 1 to 5 and drops exact duplicates. A rating of 0
marks a comment left without a rating. The same calendar columns are added.

`interactions_train.csv` is the default because the 2025 version used it. It holds a subset of the ratings, and
its trend differs from that of the complete file: see [findings.md](findings.md#ratings). To prepare every rating
and serve the application on it:

```bash
make full DATA_DIR=<folder> RATINGS=RAW_interactions.csv
```

## The manifest

`manifest.json` records:

| Field | Content |
|---|---|
| `prepared_at` | Date and time, UTC |
| `synthetic` | Whether the data comes from the sample generator |
| `sources`, `outputs` | SHA-256 of the files read and of the files written |
| `weekend_definition` | The days counted as weekend |
| `rating_source` | Ratings file used |
| `recipes` | Raw rows, rows removed by rules 1 to 3, thresholds of rule 3, rows kept |
| `ratings` | Raw rows and rows kept |

The figures for the full dataset are in [findings.md](findings.md).
