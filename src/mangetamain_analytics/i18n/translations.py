"""Interface texts, in English and in French.

This is the only file of the repository that contains French. ``TRANSLATIONS[category][key]`` holds
an ``"en"`` and a ``"fr"`` text; the categories are the four pages, plus ``common`` and ``pages``.
"""

TRANSLATIONS = {
    "common": {
        "refresh_button": {"en": "Refresh", "fr": "Rafraîchir"},
        "last_update": {"en": "Data prepared on", "fr": "Données préparées le"},
        "data_badge": {"en": "Food.com data", "fr": "Données Food.com"},
        "data_badge_synthetic": {"en": "Synthetic data", "fr": "Données fictives"},
        "synthetic_banner": {
            "en": "**Synthetic data.** These charts come from a generated sample, not from Food.com. The effects they show were written into the sample; they say nothing about real recipes.",
            "fr": "**Données fictives.** Ces graphiques viennent d'un échantillon généré, pas de Food.com. Les effets visibles ont été inscrits dans l'échantillon ; ils ne disent rien des vraies recettes.",
        },
        "data_missing": {
            "en": "Data could not be loaded. {error}",
            "fr": "Les données n'ont pas pu être chargées. {error}",
        },
        "version": {"en": "Version", "fr": "Version"},
        "documentation": {"en": "Documentation", "fr": "Documentation"},
        "analyses_section": {"en": "ANALYSES", "fr": "ANALYSES"},
        "year_range": {"en": "Year range", "fr": "Plage d'années"},
        "show_values": {"en": "Show values", "fr": "Afficher les valeurs"},
        "show_proportional_bubbles": {
            "en": "Bubbles sized by number of recipes",
            "fr": "Bulles selon le nombre de recettes",
        },
        "dispersion_interval": {"en": "Interval shown", "fr": "Intervalle affiché"},
        "detailed_statistics": {"en": "Detailed statistics", "fr": "Statistiques détaillées"},
        "detailed_regression_stats": {"en": "Detailed regressions", "fr": "Détail des régressions"},
        "years": {"en": "Years", "fr": "Années"},
        "average_per_year": {"en": "Average per year", "fr": "Moyenne par an"},
        "label_median": {"en": "Median", "fr": "Médiane"},
        "label_average": {"en": "Average", "fr": "Moyenne"},
        "std_dev": {"en": "Std dev", "fr": "Écart-type"},
        "current_average": {"en": "Average in {year}", "fr": "Moyenne en {year}"},
        "current_median": {"en": "Median in {year}", "fr": "Médiane en {year}"},
        "average_slope": {"en": "Slope of the average", "fr": "Pente de la moyenne"},
        "median_slope": {"en": "Slope of the median", "fr": "Pente de la médiane"},
        "current_dispersion": {"en": "Interval width in {year}", "fr": "Largeur de l'intervalle en {year}"},
        "average_per_day": {"en": "Average per day", "fr": "Moyenne par jour"},
        "global_average": {"en": "Average of seasons", "fr": "Moyenne des saisons"},
        "weekday_average": {"en": "Weekday (average)", "fr": "Semaine (moyenne)"},
        "weekend_average": {"en": "Weekend (average)", "fr": "Week-end (moyenne)"},
        "average_observed": {"en": "Average (observed)", "fr": "Moyenne (observée)"},
        "median_observed": {"en": "Median (observed)", "fr": "Médiane (observée)"},
        "volume_average": {"en": "Volume (average)", "fr": "Volume (moyenne)"},
        "volume_median": {"en": "Volume (median)", "fr": "Volume (médiane)"},
        "observed_trend": {"en": "Observed", "fr": "Observé"},
        "theoretical_line": {"en": "Normal distribution", "fr": "Loi normale"},
        "view_raw_values": {"en": "Values before standardisation", "fr": "Valeurs avant standardisation"},
        "avg_duration_season_iqr": {
            "en": "Average, median and quartiles",
            "fr": "Moyenne, médiane et quartiles",
        },
        "deviation_from_average": {"en": "Gap to the average day (%)", "fr": "Écart au jour moyen (%)"},
        "axis_period": {"en": "Period", "fr": "Période"},
        "axis_minutes": {"en": "Minutes", "fr": "Minutes"},
        "axis_season": {"en": "Season", "fr": "Saison"},
        "axis_year": {"en": "Year", "fr": "Année"},
        "difference": {"en": "Weekend against weekday", "fr": "Week-end face à la semaine"},
        "duration_by_period": {"en": "Average, median and quartiles", "fr": "Moyenne, médiane et quartiles"},
        "duration_boxplot": {"en": "Distribution (box plot)", "fr": "Distribution (boxplot)"},
        "recipes_per_season_title": {"en": "Recipes per calendar day", "fr": "Recettes par jour calendaire"},
        "seasonal_split": {"en": "Share of all recipes (%)", "fr": "Part du total des recettes (%)"},
        "complexity_score_label": {"en": "Complexity score", "fr": "Score de complexité"},
        "number_of_steps": {"en": "Number of steps", "fr": "Nombre d'étapes"},
        "number_of_ingredients": {"en": "Number of ingredients", "fr": "Nombre d'ingrédients"},
        "nutrition_profile_normalized": {
            "en": "Standardised averages of each season",
            "fr": "Moyennes standardisées de chaque saison",
        },
        "max_min_range": {"en": "Max-min range", "fr": "Écart max-min"},
        "calorie_range": {"en": "Calorie range", "fr": "Écart de calories"},
        "variables_kept": {"en": "Kept", "fr": "Retenus"},
        "top_displayed": {"en": "Shown", "fr": "Affichés"},
        "protein_pct_label": {"en": "Protein (% daily value)", "fr": "Protéines (% apport journalier)"},
        "fat_pct_label": {"en": "Fat (% daily value)", "fr": "Lipides (% apport journalier)"},
        "sat_fat_pct_label": {"en": "Sat. fat (% daily value)", "fr": "Graisses sat. (% apport journalier)"},
        "nutrients_analyzed": {"en": "Nutrients", "fr": "Nutriments"},
        "significant_differences": {"en": "With p < 0.05", "fr": "Avec p < 0.05"},
        "zscore_axis": {"en": "Z-score<br>(deviation from mean)", "fr": "Z-score<br>(écart à la moyenne)"},
        "seasonal_usage": {"en": "Share of<br>recipes (%)", "fr": "Part des<br>recettes (%)"},
        "steps_short": {"en": "Steps", "fr": "Étapes"},
        "ingredients_short": {"en": "Ingredients", "fr": "Ingrédients"},
        "no_data_available": {"en": "No data available", "fr": "Aucune donnée disponible"},
        "weighted_mean_metric": {"en": "Weighted mean", "fr": "Moyenne pondérée"},
        "sugar_pct": {"en": "Sugar (% daily value)", "fr": "Sucres (% apport journalier)"},
        "carbs_pct": {"en": "Carbs (% daily value)", "fr": "Glucides (% apport journalier)"},
        "mean_calories": {"en": "Mean calories", "fr": "Calories moyennes"},
        "total_recipes": {"en": "Total recipes", "fr": "Total recettes"},
        "recipes": {"en": "Recipes", "fr": "Recettes"},
        "number_of_recipes": {"en": "Number of recipes", "fr": "Nombre de recettes"},
        "nutrients": {"en": "Nutrients", "fr": "Nutriments"},
        "test_significant": {"en": "significant difference", "fr": "différence significative"},
        "test_not_significant": {"en": "no significant difference", "fr": "aucune différence significative"},
        "sodium_pct_label": {"en": "Sodium (% daily value)", "fr": "Sodium (% apport journalier)"},
        "complexity_definition": {
            "en": "Complexity score = ln(1 + minutes) + steps + 0.5 × ingredients. The formula is a convention of this project, not a standard measure.",
            "fr": "Score de complexité = ln(1 + minutes) + étapes + 0,5 × ingrédients. La formule est une convention de ce projet, pas une mesure standard.",
        },
    },
    "pages": {
        "trends": {"en": "Years", "fr": "Années"},
        "seasonality": {"en": "Seasons", "fr": "Saisons"},
        "weekend": {"en": "Weekends", "fr": "Week-ends"},
        "ratings": {"en": "Ratings", "fr": "Notes"},
    },
    "trends": {
        "main_title": {"en": "Recipes by year (1999-2018)", "fr": "Les recettes par année (1999-2018)"},
        "main_description": {
            "en": "How recipes change from year to year. The lines are weighted least squares (WLS) regressions: each year counts in proportion to its number of recipes.",
            "fr": "Comment les recettes changent d'une année à l'autre. Les droites sont des régressions par moindres carrés pondérés (WLS) : chaque année compte en proportion de son nombre de recettes.",
        },
        "volume_title": {"en": "Number of recipes", "fr": "Nombre de recettes"},
        "volume_interpretation": {
            "en": """**Statistical interpretation**

From {first_year} to {last_year}, the number of posted recipes goes from {n_first:,} to {n_last:,}, with a maximum of **{n_peak:,} in {peak_year}**.
The distribution of the yearly counts is **{normality}** (R² of the Q-Q plot = {r2:.2f}).""",
            "fr": """**Interprétation statistique**

De {first_year} à {last_year}, le nombre de recettes postées passe de {n_first:,} à {n_last:,}, avec un maximum de **{n_peak:,} en {peak_year}**.
La distribution des volumes annuels est **{normality}** (R² du Q-Q plot = {r2:.2f}).""",
        },
        "duration_title": {"en": "Preparation time", "fr": "Durée de préparation"},
        "duration_interpretation": {
            "en": """**Statistical interpretation**

Average preparation time changes by **{slope_mean:+.2f} min per year** (p {p_mean}) and the median by
**{slope_median:+.2f} min per year** (p {p_median}), with years weighted by their number of recipes.
Duration is one part of the complexity score below; the other two are the steps and the ingredients.""",
            "fr": """**Interprétation statistique**

La durée moyenne de préparation évolue de **{slope_mean:+.2f} min par an** (p {p_mean}) et la médiane de
**{slope_median:+.2f} min par an** (p {p_median}), chaque année étant pondérée par son nombre de recettes.
La durée est une partie du score de complexité ci-dessous ; les deux autres sont les étapes et les ingrédients.""",
        },
        "complexity_title": {"en": "Complexity", "fr": "Complexité"},
        "nutrition_title": {"en": "Nutrition", "fr": "Nutrition"},
        "nutrition_interpretation": {
            "en": """**Statistical interpretation**

Weighted regressions give the following slopes per year: calories **{calories:+.1f} kcal**, carbs **{carbs:+.2f}**,
fat **{fat:+.2f}** and protein **{protein:+.2f}** points of daily value. Weighted R² lies between
{r2_min:.2f} and {r2_max:.2f}; the largest p-value is {p_max:.1e}.

Median calories change by {calories_median:+.1f} kcal per year: the averages also reflect recipes with extreme values.""",
            "fr": """**Interprétation statistique**

Les régressions pondérées donnent les pentes annuelles suivantes : calories **{calories:+.1f} kcal**, glucides **{carbs:+.2f}**,
lipides **{fat:+.2f}** et protéines **{protein:+.2f}** points d'apport journalier. Les R² pondérés vont de
{r2_min:.2f} à {r2_max:.2f} ; la plus grande p-value est {p_max:.1e}.

Les calories médianes évoluent de {calories_median:+.1f} kcal par an : les moyennes reflètent aussi des recettes aux valeurs extrêmes.""",
        },
        "ingredients_title": {"en": "Ingredients", "fr": "Ingrédients"},
        "ingredients_interpretation": {
            "en": """**Statistical interpretation**

Largest increases between {min_year} and {max_year}: {increases}. Largest decreases: {decreases}.
These gaps compare two years, with {n_min:,} and {n_max:,} recipes.

The number of distinct ingredients goes from {u_min:,} in {min_year} to {u_max:,} in {max_year}, with a maximum of {u_peak:,} in {peak_year}.
It depends on the number of posted recipes, so it does not measure diversity by itself.""",
            "fr": """**Interprétation statistique**

Plus fortes hausses entre {min_year} et {max_year} : {increases}. Plus fortes baisses : {decreases}.
Ces écarts comparent deux années, de {n_min:,} et {n_max:,} recettes.

Le nombre d'ingrédients différents passe de {u_min:,} en {min_year} à {u_max:,} en {max_year}, avec un maximum de {u_peak:,} en {peak_year}.
Il dépend du nombre de recettes postées et ne mesure donc pas à lui seul la diversité.""",
        },
        "tags_title": {"en": "Tags", "fr": "Tags"},
        "tags_interpretation": {
            "en": """**Statistical interpretation**

Largest increases between {min_year} and {max_year}: {increases}. Largest decreases: {decreases}.
These gaps compare two years, with {n_min:,} and {n_max:,} recipes.

The number of distinct tags goes from {u_min:,} in {min_year} to {u_max:,} in {max_year}, with a maximum of {u_peak:,} in {peak_year}.""",
            "fr": """**Interprétation statistique**

Plus fortes hausses entre {min_year} et {max_year} : {increases}. Plus fortes baisses : {decreases}.
Ces écarts comparent deux années, de {n_min:,} et {n_max:,} recettes.

Le nombre de tags différents passe de {u_min:,} en {min_year} à {u_max:,} en {max_year}, avec un maximum de {u_peak:,} en {peak_year}.""",
        },
        "ingredients_most_frequent": {
            "en": "{n} most frequent ingredients",
            "fr": "Les {n} ingrédients les plus fréquents",
        },
        "ingredients_diversity_evolution": {
            "en": "Distinct ingredients per year",
            "fr": "Ingrédients distincts par an",
        },
        "ingredients_top_increases_short": {
            "en": "{n} largest increases ({min_year}→{max_year})",
            "fr": "Les {n} plus fortes hausses ({min_year}→{max_year})",
        },
        "ingredients_top_decreases_short": {
            "en": "{n} largest decreases ({min_year}→{max_year})",
            "fr": "Les {n} plus fortes baisses ({min_year}→{max_year})",
        },
        "ingredients_top_increases": {
            "en": "{n} largest increases, year by year",
            "fr": "Les {n} plus fortes hausses, par année",
        },
        "ingredients_top_decreases": {
            "en": "{n} largest decreases, year by year",
            "fr": "Les {n} plus fortes baisses, par année",
        },
        "tags_most_frequent": {"en": "{n} most frequent tags", "fr": "Les {n} tags les plus fréquents"},
        "tags_diversity_evolution": {"en": "Distinct tags per year", "fr": "Tags distincts par an"},
        "tags_top_increases_short": {
            "en": "{n} largest increases ({min_year}→{max_year})",
            "fr": "Les {n} plus fortes hausses ({min_year}→{max_year})",
        },
        "tags_top_decreases_short": {
            "en": "{n} largest decreases ({min_year}→{max_year})",
            "fr": "Les {n} plus fortes baisses ({min_year}→{max_year})",
        },
        "tags_top_increases": {
            "en": "{n} largest increases, year by year",
            "fr": "Les {n} plus fortes hausses, par année",
        },
        "tags_top_decreases": {
            "en": "{n} largest decreases, year by year",
            "fr": "Les {n} plus fortes baisses, par année",
        },
        "axis_total_occurrences": {"en": "Occurrences", "fr": "Occurrences"},
        "axis_unique_ingredients": {"en": "Distinct ingredients", "fr": "Ingrédients distincts"},
        "axis_unique_tags": {"en": "Distinct tags", "fr": "Tags distincts"},
        "axis_frequency": {"en": "Share of recipes", "fr": "Part des recettes"},
        "duration_evolution_title": {
            "en": "Preparation time per year (minutes)",
            "fr": "Durée de préparation par an (minutes)",
        },
        "info_shaded_area": {
            "en": "The shaded area is the {quantile} of the preparation times of each year. In {year}, it is **{dispersion:.1f} minutes** wide.",
            "fr": "La zone colorée montre l'intervalle {quantile} des durées de chaque année. En {year}, elle est large de **{dispersion:.1f} minutes**.",
        },
        "axis_observed_quantiles": {"en": "Observed quantiles", "fr": "Quantiles observés"},
        "axis_theoretical_quantiles": {
            "en": "Theoretical quantiles (normal distribution)",
            "fr": "Quantiles théoriques (loi normale)",
        },
        "hover_year_regression": {
            "en": "<b>Year %{x}</b><br>Regression: %{y:.1f} min<extra></extra>",
            "fr": "<b>Année %{x}</b><br>Régression: %{y:.1f} min<extra></extra>",
        },
        "stats_label_intercept": {"en": "**Intercept:** {value:.2f}", "fr": "**Intercept:** {value:.2f}"},
        "stats_label_pvalue": {"en": "**p-value:** {value:.4e}", "fr": "**p-value:** {value:.4e}"},
        "stats_label_r2_normality": {
            "en": "**R² of the Q-Q plot:** {value:.4f}",
            "fr": "**R² du Q-Q plot :** {value:.4f}",
        },
        "stats_label_r2_weighted": {
            "en": "**Weighted R²:** {value:.4f}",
            "fr": "**R² pondéré:** {value:.4f}",
        },
        "stats_label_slope": {"en": "**Slope:** {value:.6f} min/year", "fr": "**Pente:** {value:.6f} min/an"},
        "stats_section_mean": {"en": "### Average", "fr": "### Moyenne"},
        "stats_section_median": {"en": "### Median", "fr": "### Médiane"},
        "complexity_interpretation": {
            "en": """**Statistical interpretation**

The weighted linear regression gives a slope of **{slope:+.3f} per year** for the average complexity score
(R² = {r2:.2f}, p {pvalue}). The number of steps ({slope_steps:+.3f} per year) and of ingredients
({slope_ingredients:+.3f} per year) both enter this score, together with duration.""",
            "fr": """**Interprétation statistique**

La régression linéaire pondérée donne une pente de **{slope:+.3f} par an** pour le score moyen de complexité
(R² = {r2:.2f}, p {pvalue}). Le nombre d'étapes ({slope_steps:+.3f} par an) et le nombre d'ingrédients
({slope_ingredients:+.3f} par an) entrent tous deux dans ce score, avec la durée.""",
        },
        "recipes_per_year": {"en": "Number of recipes per year", "fr": "Nombre de recettes par année"},
        "qq_plot_title": {
            "en": "Q-Q plot against a normal distribution",
            "fr": "Q-Q plot face à une loi normale",
        },
        "hover_qq": {
            "en": "Theoretical: %{x:.2f}<br>Observed: %{y:,.0f}<extra></extra>",
            "fr": "Théorique: %{x:.2f}<br>Observé: %{y:,.0f}<extra></extra>",
        },
        "coef_variation": {"en": "Coef. of variation", "fr": "Coef. variation"},
        "interval": {"en": "Q{low}-Q{high} interval", "fr": "Q{low}-Q{high}"},
        "gap_between_quantiles": {
            "en": "Gap between Q{high} and Q{low}",
            "fr": "Écart entre Q{high} et Q{low}",
        },
        "min_per_year": {"en": "min/year", "fr": "min/an"},
        "per_year": {"en": "/year", "fr": "/an"},
        "slope": {"en": "Slope", "fr": "Pente"},
        "regression_mean": {"en": "Regression of the average", "fr": "Régression de la moyenne"},
        "regression_median": {"en": "Regression of the median", "fr": "Régression de la médiane"},
        "regression_wls": {"en": "WLS regression", "fr": "Régression WLS"},
        "interval_iqr": {"en": "Q25-Q75 (classic IQR)", "fr": "Q25-Q75 (IQR classique)"},
        "interval_wide": {"en": "Q10-Q90 (wide)", "fr": "Q10-Q90 (Large)"},
        "interval_very_wide": {"en": "Q5-Q95 (very wide)", "fr": "Q5-Q95 (Très large)"},
        "interval_narrow": {"en": "Q33-Q66 (narrow)", "fr": "Q33-Q66 (Étroit)"},
        "change_in_frequency": {
            "en": "Change in share of recipes",
            "fr": "Variation de la part des recettes",
        },
        "too_few_years": {
            "en": "Select at least {n} years: a regression or a Q-Q plot on fewer points means little.",
            "fr": "Choisir au moins {n} années : sur moins de points, une régression ou un Q-Q plot ne veut pas dire grand-chose.",
        },
        "normality_close": {"en": "close to a normal distribution", "fr": "proche d'une loi normale"},
        "normality_slightly_off": {
            "en": "slightly away from a normal distribution",
            "fr": "un peu éloignée d'une loi normale",
        },
        "normality_far": {"en": "far from a normal distribution", "fr": "loin d'une loi normale"},
    },
    "seasonality": {
        "main_title": {"en": "Recipes by season (1999-2018)", "fr": "Les recettes par saison (1999-2018)"},
        "main_description": {
            "en": """Recipes compared by the season of their posting date:

- **Winter**: December, January, February
- **Spring**: March, April, May
- **Summer**: June, July, August
- **Autumn**: September, October, November""",
            "fr": """Recettes comparées selon la saison de leur date de publication :

- **Winter** (hiver) : décembre, janvier, février
- **Spring** (printemps) : mars, avril, mai
- **Summer** (été) : juin, juillet, août
- **Autumn** (automne) : septembre, octobre, novembre""",
        },
        "volume_title": {"en": "When recipes are posted", "fr": "Quand les recettes sont postées"},
        "volume_interpretation": {
            "en": """**Statistical interpretation**

**Chi-squared goodness-of-fit test** against the number of calendar days of each season: {verdict} (p {p}).
**{season}** is the furthest from the average day, at **{gap:+.1f}%**; the other seasons lie between {others_min:+.1f}% and {others_max:+.1f}%.""",
            "fr": """**Interprétation statistique**

**Test du χ² d'ajustement** au nombre de jours calendaires de chaque saison : {verdict} (p {p}).
**{season}** s'écarte le plus du jour moyen, à **{gap:+.1f}%** ; les autres saisons vont de {others_min:+.1f}% à {others_max:+.1f}%.""",
        },
        "duration_title": {"en": "Preparation time", "fr": "Durée de préparation"},
        "duration_interpretation": {
            "en": """**Statistical interpretation**

**Kruskal-Wallis test** on duration: {verdict} between seasons (p {p}).
The average goes from {min:.1f} min in **{min_season}** to {max:.1f} min in **{max_season}**.""",
            "fr": """**Interprétation statistique**

**Test de Kruskal-Wallis** sur la durée : {verdict} entre saisons (p {p}).
La moyenne va de {min:.1f} min en **{min_season}** à {max:.1f} min en **{max_season}**.""",
        },
        "complexity_title": {"en": "Complexity", "fr": "Complexité"},
        "complexity_interpretation": {
            "en": """**Statistical interpretation**

**Kruskal-Wallis test** on the score: {verdict} between seasons (p {p_score}). Steps: p {p_steps}; ingredients: p {p_ingredients}.
The average score goes from {min:.2f} in **{min_season}** to {max:.2f} in **{max_season}**, a gap of {gap:.1f}%.""",
            "fr": """**Interprétation statistique**

**Test de Kruskal-Wallis** sur le score : {verdict} entre saisons (p {p_score}). Étapes : p {p_steps} ; ingrédients : p {p_ingredients}.
Le score moyen va de {min:.2f} en **{min_season}** à {max:.2f} en **{max_season}**, soit un écart de {gap:.1f}%.""",
        },
        "nutrition_title": {"en": "Nutrition", "fr": "Nutrition"},
        "nutrition_interpretation": {
            "en": """**Statistical interpretation**

**Kruskal-Wallis tests** compare the six nutrients between seasons (largest p-value: {p_max:.1e}).
Recipes posted in **{max_season}** are the most caloric ({max:.0f} kcal on average), those posted in **{min_season}** the lightest ({min:.0f} kcal).""",
            "fr": """**Interprétation statistique**

Les **tests de Kruskal-Wallis** comparent les six nutriments entre saisons (plus grande p-value : {p_max:.1e}).
Les recettes postées en **{max_season}** sont les plus caloriques ({max:.0f} kcal en moyenne), celles postées en **{min_season}** les plus légères ({min:.0f} kcal).""",
        },
        "ingredients_title": {"en": "Ingredients that vary most", "fr": "Ingrédients qui varient le plus"},
        "ingredients_interpretation": {
            "en": """**Statistical interpretation**

Of {total:,} ingredients, **{n}** appear in at least 1% of the recipes of an average season and vary by at least 0.5pp between seasons.
Among the {n_top} most variable ones shown above, the largest **Chi-squared** p-value is {p_max:.1e}.

Season in which each of them is most frequent:
{by_season}""",
            "fr": """**Interprétation statistique**

Sur {total:,} ingrédients, **{n}** apparaissent dans au moins 1% des recettes d'une saison moyenne et varient d'au moins 0.5pp entre saisons.
Parmi les {n_top} plus variables, affichés ci-dessus, la plus grande p-value du **χ²** est {p_max:.1e}.

Saison où chacun est le plus fréquent :
{by_season}""",
        },
        "tags_title": {"en": "Tags that vary most", "fr": "Tags qui varient le plus"},
        "tags_interpretation": {
            "en": """**Statistical interpretation**

Of {total:,} tags, **{n}** appear in at least 1% of the recipes of an average season and vary by at least 0.5pp between seasons.
Among the {n_top} most variable ones shown above, the largest **Chi-squared** p-value is {p_max:.1e}.

Season in which each of them is most frequent:
{by_season}""",
            "fr": """**Interprétation statistique**

Sur {total:,} tags, **{n}** apparaissent dans au moins 1% des recettes d'une saison moyenne et varient d'au moins 0.5pp entre saisons.
Parmi les {n_top} plus variables, affichés ci-dessus, la plus grande p-value du **χ²** est {p_max:.1e}.

Saison où chacun est le plus fréquent :
{by_season}""",
        },
        "season_most_steps": {"en": "{season} (most steps)", "fr": "{season} (+ d'étapes)"},
        "steps_count": {"en": "{count:.1f} steps", "fr": "{count:.1f} étapes"},
        "season_most_ingredients": {"en": "{season} (most ingredients)", "fr": "{season} (+ d'ingrédients)"},
        "season_lightest": {"en": "{season} (fewest calories)", "fr": "{season} (- de calories)"},
        "calories_count": {"en": "{calories:.0f} kcal", "fr": "{calories:.0f} kcal"},
        "season_most_complex": {"en": "{season} (most complex)", "fr": "{season} (+ complexe)"},
        "season_most_caloric": {"en": "{season} (most calories)", "fr": "{season} (+ de calories)"},
        "hover_mean_minutes": {
            "en": "<b>%{x}</b><br>Mean: %{y:.1f} min<extra></extra>",
            "fr": "<b>%{x}</b><br>Moyenne: %{y:.1f} min<extra></extra>",
        },
        "hover_median_minutes": {
            "en": "<b>%{x}</b><br>Median: %{y:.1f} min<extra></extra>",
            "fr": "<b>%{x}</b><br>Médiane: %{y:.1f} min<extra></extra>",
        },
        "hover_complexity": {
            "en": "<b>%{x}</b><br>Complexity: %{y:.2f}<extra></extra>",
            "fr": "<b>%{x}</b><br>Complexité: %{y:.2f}<extra></extra>",
        },
        "hover_ingredients": {
            "en": "<b>%{x}</b><br>Ingredients: %{y:.1f}<extra></extra>",
            "fr": "<b>%{x}</b><br>Ingrédients: %{y:.1f}<extra></extra>",
        },
        "hover_season_freq": {
            "en": "<b>%{y}</b><br>Season: %{x}<br>Frequency: %{z:.1f}%<extra></extra>",
            "fr": "<b>%{y}</b><br>Saison: %{x}<br>Fréquence: %{z:.1f}%<extra></extra>",
        },
        "ingredients_analyzed": {"en": "Distinct ingredients", "fr": "Ingrédients distincts"},
        "tags_analyzed": {"en": "Distinct tags", "fr": "Tags distincts"},
        "ingredients_variability": {
            "en": "Ingredients that vary most between seasons",
            "fr": "Ingrédients qui varient le plus entre saisons",
        },
        "tags_variability": {
            "en": "Tags that vary most between seasons",
            "fr": "Tags qui varient le plus entre saisons",
        },
        "ingredients_axis": {"en": "Ingredient", "fr": "Ingrédient"},
        "tags_axis": {"en": "Tag", "fr": "Tag"},
    },
    "weekend": {
        "main_title": {"en": "Weekdays and weekends (1999-2018)", "fr": "Semaine et week-end (1999-2018)"},
        "main_description": {
            "en": "Recipes posted from Monday to Friday, compared with recipes posted on Saturday and Sunday.",
            "fr": "Recettes postées du lundi au vendredi, comparées à celles postées le samedi et le dimanche.",
        },
        "volume_title": {"en": "When recipes are posted", "fr": "Quand les recettes sont postées"},
        "volume_interpretation": {
            "en": """**Statistical interpretation**

**Chi-squared goodness-of-fit test** against the number of weekdays and weekend days in the calendar: {verdict} (p {p}).
On average, **{weekday} recipes per weekday** against **{weekend} per weekend day**, that is {gap:+.0f}%.

**{busiest_day}** is the most active day ({max_gap:+.1f}% from the average day) and **{quietest_day}** the least active ({min_gap:+.1f}%).""",
            "fr": """**Interprétation statistique**

**Test du χ² d'ajustement** au nombre de jours de semaine et de week-end du calendrier : {verdict} (p {p}).
En moyenne, **{weekday} recettes par jour de semaine** contre **{weekend} par jour de week-end**, soit {gap:+.0f}%.

**{busiest_day}** est le jour le plus actif ({max_gap:+.1f}% par rapport au jour moyen) et **{quietest_day}** le moins actif ({min_gap:+.1f}%).""",
        },
        "duration_title": {"en": "Preparation time", "fr": "Durée de préparation"},
        "duration_interpretation": {
            "en": """**Statistical interpretation**

**Welch's t-test**: {verdict} (p {p}). Average duration is {weekday:.1f} min on weekdays and {weekend:.1f} min on weekends ({gap:+.2f}%).""",
            "fr": """**Interprétation statistique**

**Test t de Welch** : {verdict} (p {p}). La durée moyenne est de {weekday:.1f} min en semaine et de {weekend:.1f} min le week-end ({gap:+.2f}%).""",
        },
        "complexity_title": {"en": "Complexity", "fr": "Complexité"},
        "complexity_interpretation": {
            "en": """**Statistical interpretation**

**Welch's t-test** on the complexity score: {verdict} (p {p}). The average score is {weekday:.2f} on weekdays and {weekend:.2f} on weekends ({gap:+.2f}%).""",
            "fr": """**Interprétation statistique**

**Test t de Welch** sur le score de complexité : {verdict} (p {p}). Le score moyen est de {weekday:.2f} en semaine et de {weekend:.2f} le week-end ({gap:+.2f}%).""",
        },
        "nutrition_title": {"en": "Nutrition", "fr": "Nutrition"},
        "nutrition_interpretation": {
            "en": """**Statistical interpretation**

**Welch's t-tests** on six nutrients. Those with p < 0.05: {items}.
The p-values are not corrected for the number of tests; `docs/findings.md` also gives corrected ones.""",
            "fr": """**Interprétation statistique**

**Tests t de Welch** sur six nutriments. Ceux où p < 0.05 : {items}.
Les p-values ne sont pas corrigées du nombre de tests ; `docs/findings.md` en donne aussi des corrigées.""",
        },
        "ingredients_title": {"en": "Ingredients that vary most", "fr": "Ingrédients qui varient le plus"},
        "ingredients_interpretation": {
            "en": """**Statistical interpretation**

Kept: ingredients with frequency ≥ 1% (average of weekdays and weekends), absolute difference ≥ 0.2pp and p < 0.05 (**Chi-squared**), that is **{n}** out of {total:,}.

**More frequent on weekends**: {weekend}. **More frequent on weekdays**: {weekday}.

The largest gap is {max:.2f}pp, and p-values are not corrected for the number of tests.""",
            "fr": """**Interprétation statistique**

Gardés : ingrédients de fréquence ≥ 1% (moyenne semaine et week-end), avec un écart absolu ≥ 0.2pp et p < 0.05 (**χ²**), soit **{n}** sur {total:,}.

**Plus fréquents le week-end** : {weekend}. **Plus fréquents en semaine** : {weekday}.

Le plus grand écart est de {max:.2f}pp, et les p-values ne sont pas corrigées du nombre de tests.""",
        },
        "tags_title": {"en": "Tags that vary most", "fr": "Tags qui varient le plus"},
        "tags_interpretation": {
            "en": """**Statistical interpretation**

Kept: tags with frequency ≥ 1% (average of weekdays and weekends), absolute difference ≥ 0.2pp and p < 0.05 (**Chi-squared**), that is **{n}** out of {total:,}.

**More frequent on weekends**: {weekend}. **More frequent on weekdays**: {weekday}.

The largest gap is {max:.2f}pp, and p-values are not corrected for the number of tests.""",
            "fr": """**Interprétation statistique**

Gardés : tags de fréquence ≥ 1% (moyenne semaine et week-end), avec un écart absolu ≥ 0.2pp et p < 0.05 (**χ²**), soit **{n}** sur {total:,}.

**Plus fréquents le week-end** : {weekend}. **Plus fréquents en semaine** : {weekday}.

Le plus grand écart est de {max:.2f}pp, et les p-values ne sont pas corrigées du nombre de tests.""",
        },
        "complexity_weekday": {"en": "Weekday (score)", "fr": "Semaine (score)"},
        "complexity_weekend": {"en": "Weekend (score)", "fr": "Week-end (score)"},
        "max_gap": {"en": "Largest gap: {nutrient}", "fr": "Plus grand écart : {nutrient}"},
        "none": {"en": "none", "fr": "aucun"},
        "weekdays_short": {"en": "Mon Tue Wed Thu Fri Sat Sun", "fr": "Lun Mar Mer Jeu Ven Sam Dim"},
        "weekday_per_day": {"en": "Weekday (recipes/day)", "fr": "Semaine (recettes/j)"},
        "weekend_per_day": {"en": "Weekend (recipes/day)", "fr": "Week-end (recettes/j)"},
        "recipes_per_day": {"en": "Recipes/day", "fr": "Recettes/jour"},
        "day_of_week": {"en": "Day of the week", "fr": "Jour de la semaine"},
        "weekday_iqr": {"en": "Weekday Q1-Q3 gap", "fr": "Écart Q1-Q3, semaine"},
        "total_tags": {"en": "Distinct tags", "fr": "Tags distincts"},
        "variable_tags": {"en": "Kept", "fr": "Retenus"},
        "mean_volume_per_day": {"en": "Recipes per calendar day", "fr": "Recettes par jour calendaire"},
        "seven_days": {"en": "By day of the week", "fr": "Selon le jour de la semaine"},
        "gap": {"en": "Gap", "fr": "Écart"},
        "nutrition_chart_title": {
            "en": "Weekend average compared with weekdays<br><sub>(* p < 0.05)</sub>",
            "fr": "Moyenne du week-end comparée à la semaine<br><sub>(* p < 0.05)</sub>",
        },
        "busiest_day": {"en": "Busiest day: {day}", "fr": "Jour le plus actif : {day}"},
        "global_mean": {"en": "All days:<br>{value}", "fr": "Moyenne :<br>{value}"},
        "top_ingredients_title": {
            "en": "{n} largest gaps (positive: more frequent on weekends)",
            "fr": "Les {n} plus grands écarts (positif : plus fréquent le week-end)",
        },
        "top_tags_title": {
            "en": "{n} largest gaps (positive: more frequent on weekends)",
            "fr": "Les {n} plus grands écarts (positif : plus fréquent le week-end)",
        },
        "deviation_pct": {"en": "Gap (%)", "fr": "Écart (%)"},
        "weekend_difference": {"en": "Gap (%)", "fr": "Écart (%)"},
        "total_ingredients": {"en": "Distinct ingredients", "fr": "Ingrédients distincts"},
        "variable_ingredients": {"en": "Kept", "fr": "Retenus"},
        "no_ingredients_pass": {
            "en": "No ingredient passes the filter (freq ≥1%, |diff| ≥0.2pp, p<0.05)",
            "fr": "Aucun ingrédient ne satisfait les critères de filtrage (freq ≥1%, |diff| ≥0.2pp, p<0.05)",
        },
        "no_tags_pass": {
            "en": "No tag passes the filter (freq ≥1%, |diff| ≥0.2pp, p<0.05)",
            "fr": "Aucun tag ne satisfait les critères de filtrage (freq ≥1%, |diff| ≥0.2pp, p<0.05)",
        },
        "share_kept": {"en": "Share kept", "fr": "Part retenue"},
    },
    "ratings": {
        "main_title": {"en": "Ratings", "fr": "Les notes"},
        "main_description": {
            "en": "How the monthly average rating changes over time, and how ratings differ between seasons.",
            "fr": "Comment la note moyenne mensuelle évolue, et en quoi les notes diffèrent d'une saison à l'autre.",
        },
        "weighting_title": {"en": "Weight of each month", "fr": "Poids de chaque mois"},
        "trend_title": {"en": "Trend", "fr": "Tendance"},
        "distribution_title": {"en": "Monthly averages in detail", "fr": "Moyennes mensuelles en détail"},
        "seasonal_stats_title": {"en": "Number of ratings by season", "fr": "Nombre de notes par saison"},
        "seasonal_title": {"en": "Ratings by season", "fr": "Notes par saison"},
        "ratings_methodology_desc": {
            "en": "Some months have many more ratings than others. The charts show the weights that follow, and what they change.",
            "fr": "Certains mois ont beaucoup plus de notes que d'autres. Les graphiques montrent les poids qui en découlent, et ce qu'ils changent.",
        },
        "trend_desc": {
            "en": "Average rating of each month with its weighted regression, number of ratings, dispersion, and average rating against number of ratings.",
            "fr": "Note moyenne de chaque mois avec sa régression pondérée, nombre de notes, dispersion, et note moyenne selon le nombre de notes.",
        },
        "ratings_distribution_desc": {
            "en": "Number of ratings and average rating in each season.",
            "fr": "Nombre de notes et note moyenne de chaque saison.",
        },
        "ratings_seasonal_dashboard_desc": {
            "en": "Average, share of 5-star ratings, share of 1 and 2-star ratings, dispersion and number of ratings in each season.",
            "fr": "Moyenne, part des notes de 5 étoiles, part des notes de 1 et 2 étoiles, dispersion et nombre de notes de chaque saison.",
        },
        "monthly_volumes": {"en": "Months by number of ratings", "fr": "Mois selon le nombre de notes"},
        "weights_over_time": {"en": "Share of the total weight", "fr": "Part du poids total"},
        "ratings_by_volume": {"en": "Monthly averages", "fr": "Moyennes mensuelles"},
        "rating_variance": {
            "en": "Variance of the monthly averages",
            "fr": "Variance des moyennes mensuelles",
        },
        "rating_trend": {"en": "Average rating", "fr": "Note moyenne"},
        "rating_volume": {"en": "Number of ratings", "fr": "Nombre de notes"},
        "rating_stability": {"en": "Dispersion", "fr": "Dispersion"},
        "volume_rating_correlation": {"en": "Average against volume", "fr": "Moyenne selon le volume"},
        "ratings_by_season": {"en": "Number of ratings", "fr": "Nombre de notes"},
        "rating_stats_by_season": {"en": "Average rating", "fr": "Note moyenne"},
        "seasonal_radar": {"en": "Average rating", "fr": "Note moyenne"},
        "mean_rating_by_season": {"en": "Average rating", "fr": "Note moyenne"},
        "perfect_ratings": {"en": "5-star ratings", "fr": "Notes de 5 étoiles"},
        "negative_ratings": {"en": "1 and 2-star ratings", "fr": "Notes de 1 et 2 étoiles"},
        "rating_std_dev": {"en": "Standard deviation", "fr": "Écart-type"},
        "ci_95_label": {"en": "95% CI", "fr": "IC 95%"},
        "volume_rating_corr_metric": {"en": "Rank corr. with volume", "fr": "Corr. de rang au volume"},
        "slope_weighted": {"en": "Slope (weighted)", "fr": "Pente (pondérée)"},
        "r2_weighted_metric": {"en": "R² (weighted)", "fr": "R² (pondéré)"},
        "monthly_ratings_count": {"en": "Ratings in the month", "fr": "Notes dans le mois"},
        "normalized_weights": {"en": "Share of the weight", "fr": "Part du poids"},
        "mean_rating_label": {"en": "Average rating", "fr": "Note moyenne"},
        "std_dev": {"en": "Std dev", "fr": "Écart-type"},
        "thousands": {"en": "Ratings (thousands)", "fr": "Notes (milliers)"},
        "ratings_count": {"en": "Ratings in the month", "fr": "Notes dans le mois"},
        "view_detailed_statistics": {"en": "Detailed statistics", "fr": "Statistiques détaillées"},
        "temporal_evolution_overview": {"en": "Whole range", "fr": "Vue d'ensemble"},
        "temporal_evolution_zoomed": {"en": "Zoom around the average", "fr": "Zoom autour de la moyenne"},
        "volume_rating_correlation_detailed": {
            "en": "Average against volume",
            "fr": "Moyenne selon le volume",
        },
        "detailed_analysis_confidence": {
            "en": "Monthly averages and 95% interval of their mean",
            "fr": "Moyennes mensuelles et intervalle à 95% de leur moyenne",
        },
        "ratings_info_detailed_full": {
            "en": """**Statistical interpretation**

The weighted average rating is **{mean_rating_weighted:.3f}** (95% CI: **±{ci_95:.4f}**, allowing for the correlation between months).
Monthly averages have a weighted standard deviation of {std_dev:.3f} around it.""",
            "fr": """**Interprétation statistique**

La note moyenne pondérée est de **{mean_rating_weighted:.3f}** (IC 95% : **±{ci_95:.4f}**, en tenant compte de la corrélation entre mois).
Les moyennes mensuelles s'en écartent avec un écart-type pondéré de {std_dev:.3f}.""",
        },
        "ratings_seasonal_interpretation": {
            "en": """**Statistical interpretation**

**Kruskal-Wallis test** (H = {h_stat:.3f}, p {p_kruskal}): {verdict} between seasons. ANOVA, for comparison: F = {f_stat:.3f}, p {p_anova}.
The average goes from {worst_rating:.3f} in **{worst}** to {best_rating:.3f} in **{best}**, a gap of **{gap:.3f} points** on a scale of 5.
A low p-value says nothing about the size of the gap.""",
            "fr": """**Interprétation statistique**

**Test de Kruskal-Wallis** (H = {h_stat:.3f}, p {p_kruskal}) : {verdict} entre saisons. ANOVA, pour comparaison : F = {f_stat:.3f}, p {p_anova}.
La moyenne va de {worst_rating:.3f} en **{worst}** à {best_rating:.3f} en **{best}**, soit **{gap:.3f} point** sur une échelle de 5.
Une p-value basse ne dit rien de la taille de l'écart.""",
        },
        "ratings_info_methodology": {
            "en": """**Statistical interpretation**

Months hold from {n_min:,} to {n_max:,} ratings (coefficient of variation = **{cv_volumes:.2f}**). Each one is weighted by the square root of its number of ratings.
This is a convention, between equal weights, where a quiet month counts as much as a busy one, and weights equal to the volume, where the busiest months decide.

Slope per year for the three choices: equal weights {equal:+.4f} (p {p_equal}), square root **{root:+.4f}** (p {p_root}), volume {volume:+.4f} (p {p_volume}).""",
            "fr": """**Interprétation statistique**

Les mois comptent de {n_min:,} à {n_max:,} notes (coefficient de variation = **{cv_volumes:.2f}**). Chacun est pondéré par la racine carrée de son nombre de notes.
C'est une convention, entre des poids égaux, où un mois calme compte autant qu'un mois actif, et des poids égaux au volume, où les mois les plus actifs décident.

Pente par an pour les trois choix : poids égaux {equal:+.4f} (p {p_equal}), racine carrée **{root:+.4f}** (p {p_root}), volume {volume:+.4f} (p {p_volume}).""",
        },
        "ratings_info_temporal": {
            "en": """**Statistical interpretation**

Weighted regression: **{slope_year:+.4f} points per year** (p {p_value}, weighted R² = {r2_weighted:.3f}): {verdict}.
Once this trend is removed, the correlation between one month and the next is {neighbours:.2f}. The p-value allows for it up to a year apart (Newey-West).

The weighted rank correlation between monthly volume and average rating is **{vol_qual_weighted:+.3f}**.
These figures only hold for the file that was loaded (`{source}`).""",
            "fr": """**Interprétation statistique**

Régression pondérée : **{slope_year:+.4f} point par an** (p {p_value}, R² pondéré = {r2_weighted:.3f}) : {verdict}.
Une fois cette tendance retirée, la corrélation d'un mois au suivant est de {neighbours:.2f}. La p-value en tient compte jusqu'à un an d'écart (Newey-West).

La corrélation de rang pondérée entre volume mensuel et note moyenne est de **{vol_qual_weighted:+.3f}**.
Ces chiffres ne valent que pour le fichier chargé (`{source}`).""",
        },
        "ratings_seasonal_stats_desc": {
            "en": """**Statistical interpretation**

Number of ratings per season: coefficient of variation {cv_volumes:.3f}, and the largest season has {ratio_max_min:.2f} times the ratings of the smallest.""",
            "fr": """**Interprétation statistique**

Nombre de notes par saison : coefficient de variation {cv_volumes:.3f}, et la plus grande saison compte {ratio_max_min:.2f} fois les notes de la plus petite.""",
        },
        "ratings_detailed_overview": {
            "en": "The same monthly averages at two scales, then against the number of ratings.",
            "fr": "Les mêmes moyennes mensuelles à deux échelles, puis selon le nombre de notes.",
        },
        "trend_not_significant": {
            "en": "no significant trend at the 5% level",
            "fr": "pas de tendance significative au seuil de 5%",
        },
        "trend_significant": {
            "en": "significant trend at the 5% level",
            "fr": "tendance significative au seuil de 5%",
        },
        "weighting_impact": {"en": "Weights and their effect", "fr": "Les poids et leur effet"},
        "max_min_ratio": {"en": "Max/min ratio", "fr": "Ratio max/min"},
        "total_volume": {"en": "Total", "fr": "Total"},
        "seasons": {"en": "Seasons", "fr": "Saisons"},
        "pct_ratings_5": {"en": "Share (%)", "fr": "Part (%)"},
        "pct_ratings_2_or_less": {"en": "Share (%)", "fr": "Part (%)"},
        "best_season": {"en": "Highest average", "fr": "Moyenne la plus haute"},
        "max_gap": {"en": "Gap between seasons", "fr": "Écart entre saisons"},
        "monthly_mean_rating": {"en": "Average rating of the month", "fr": "Note moyenne du mois"},
        "unweighted": {"en": "Unweighted", "fr": "Non pondérée"},
        "weighted": {"en": "Weighted", "fr": "Pondérée"},
        "weight": {"en": "Weight", "fr": "Poids"},
        "temporal_analysis_title": {
            "en": "Slope: {slope:+.4f} points per year",
            "fr": "Pente : {slope:+.4f} point par an",
        },
        "seasonal_split_title": {
            "en": "Coefficient of variation {cv:.3f}, max/min ratio {ratio:.2f}",
            "fr": "Coefficient de variation {cv:.3f}, ratio max/min {ratio:.2f}",
        },
        "seasonal_variations_title": {
            "en": "ANOVA p {p_anova}, Kruskal-Wallis p {p_kruskal}",
            "fr": "ANOVA p {p_anova}, Kruskal-Wallis p {p_kruskal}",
        },
        "legend_raw_std": {"en": "Ratings within the month", "fr": "Notes au sein du mois"},
        "legend_trend_per_year": {
            "en": "Regression ({value:+.4f}/year)",
            "fr": "Régression ({value:+.4f}/an)",
        },
        "legend_weighted_mean": {"en": "Mean ({value:.3f})", "fr": "Moyenne ({value:.3f})"},
        "legend_weighted_regression": {"en": "Weighted regression", "fr": "Régression pondérée"},
        "legend_weighted_std": {
            "en": "Monthly averages ({value:.3f})",
            "fr": "Moyennes mensuelles ({value:.3f})",
        },
        "log_frequency": {"en": "Months (log scale)", "fr": "Mois (échelle log)"},
        "slopes_by_weight": {"en": "Slope per year, {weight}", "fr": "Pente par an, {weight}"},
        "weight_equal": {"en": "equal weights", "fr": "poids égaux"},
        "weight_root": {"en": "root of volume", "fr": "racine du volume"},
        "weight_volume": {"en": "volume", "fr": "volume"},
        "points_per_year": {"en": "{value:+.4f} pts/year", "fr": "{value:+.4f} pts/an"},
        "volume_variation": {"en": "Coefficient of variation", "fr": "Coefficient de variation"},
        "p_value_anova": {"en": "ANOVA p-value", "fr": "p-value ANOVA"},
    },
}

# Names shown in the language selector, each in its own language.
LANGUAGES = {"en": "English", "fr": "Français"}
