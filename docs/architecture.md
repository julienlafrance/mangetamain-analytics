# Architecture

```
RAW_recipes.csv ─────────┐
                         ├─ prepare_data ─► final_recipes.parquet ──────┐
interactions_train.csv ──┘                  final_interactions.parquet ─┼─► application (4 pages)
        ▲                                   manifest.json ──────────────┘
        │                                                               └─► make_findings ─► docs/findings.md
   make_sample
   (synthetic data)
```

Real and synthetic data follow the same path: only the raw files differ.

| Part | Role |
|---|---|
| `data/preparation.py` | Cleans the raw files, adds derived columns, writes Parquet files and the manifest |
| `data/sample.py` | Generates raw files with the Kaggle schema and known effects |
| `data/loaders.py` | Reads the prepared files and rejects inconsistent ones |
| `data/cached_loaders.py` | Same, behind the Streamlit cache |
| `analysis/` | Computations: a table in, a table or a small result object out. No Streamlit, no Plotly |
| `charts/` | Figures: results of `analysis` in, Plotly figures out. No data access; Streamlit only through `t`, for the language |
| `views/` | One module per page: metrics, figures and conclusions, in reading order. No test and no regression |
| `views/layout.py` | Elements shared by the pages |
| `i18n/translations.py` | Interface texts, in English and French |
| `findings.py` | Writes the published figures, with the functions of `analysis` |
| `main.py` | Sidebar, page selection, error messages |

## Data folder

Everything is read from one folder, given by `DATA_DIR`. There is no database and no remote storage.

In the 2025 version the prepared file was made by hand, and an outdated one made a whole page wrong. The
preparation now writes a [manifest](data-preparation.md#the-manifest) that says when and from what the files were
made, and the application refuses a file whose weekend flag contradicts its dates.

The sample generator writes `SYNTHETIC.json` with the hashes of its files. If those files are replaced, the
preparation stops instead of keeping the wrong label.

## Conclusions

The text under each chart is a template of `i18n/translations.py`, filled by the page. Tests look for typed
results and verdict words in the templates, and recompute with SciPy several of the p-values that select the verdicts.

## One page, three modules

`analysis`, `charts` and `views` each hold `trends.py`, `seasonality.py` (`seasons.py` in `analysis`),
`weekend.py` and `ratings.py`. To follow a figure of the weekend page, start from `views/weekend.py`: each section
calls one function of `analysis/weekend.py`, passes the result, sometimes with the summary table, to one function of
`charts/weekend.py`, then fills in the conclusion.

What several pages need sits in `analysis/statistics.py` (weighted regression, tests), `analysis/summary.py`
(the table by year, season or period), `charts/common.py` and `views/layout.py`. The package is not called `pages`
because Streamlit builds a second menu from a folder of that name.
