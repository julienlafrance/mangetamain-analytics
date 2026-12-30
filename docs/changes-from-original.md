# Changes from the original version

The application was first written in 2025 as a student team project. Before publication, its figures were
recomputed from the raw files with separate code, which is not in this repository, and compared with what the pages
displayed. This page lists
the behaviours that changed. The wrong figures of the original texts are in
[findings.md](findings.md#figures-of-the-original-version-recomputed), next to the recomputed values.

## Errors corrected

| Subject | Original | Now |
|---|---|---|
| Weekend | Friday was counted as weekend, because of an outdated data file | Saturday and Sunday; an inconsistent file is refused |
| Recipes per day | Totals of twenty years divided by 5 and by 2, even with Friday in the weekend: 28,351 "per weekday" and 29,156 "per weekend day" | Divided by the weekdays and weekend days of the calendar: 33.2 and 16.2 |
| Recipes by season | Totals compared as if the seasons had the same number of days | Recipes per calendar day |
| Menu | Every other click was ignored | Every click counts |
| Texts | 35 texts were missing and showed as `[trends.axis_year]` | All present, in both languages |
| Ingredients | Names holding a comma were cut in two; some apostrophes became quotes | Lists are parsed properly |
| Weekend "top 20" | Ranked by signed value, which hid the largest decreases | Ranked by size |
| Diversity charts | Bubble sizes changed at random on each display | Size follows the number of recipes of the year |
| 95% interval of the mean rating | Wrong formula, far too narrow | Standard error that allows for the correlation between months |
| Weekday and weekend averages | Student's t-test, which assumes equal variances; the standard deviation of calories is about twice as large on weekdays | Welch's t-test, which does not; the findings also give p-values adjusted for the number of tests (Holm) |
| Trend of the ratings | p-value computed as if months were independent | Newey-West p-value; the result is also given for other weights |
| Ratings axes | Fixed; one bar was cut off | Computed from the data |
| Dispersion bands | Nearly black, called "blue" in the text | Theme colour, called "shaded area" |
| Chart titles | "undefined", or missing | The intended title, or none |
| Season colours | Spring and autumn shared one colour | One colour per season |
| Chart layout | Axis titles, a colour bar and the mean label covered other elements | Wider gaps, label on two lines |
| Long metrics | Slopes were cut with "..." at usual window widths | Long labels and values wrap |
| Ratings page period | 1999-2018 | The years actually covered |

## Conclusions rewritten

- Every figure quoted in a conclusion is now computed from the displayed data, and the verdicts (a difference or
  not, a trend or not, close to a normal distribution or not) are chosen from the test results.
- The texts claimed that unweighted statistics give too much weight to busy months. It is the opposite: equal weights
  give a quiet month as much influence as a busy one.
- The conclusions appear in the demo too, since they describe whatever data is displayed.
- The texts claimed a complete absence of trend in the ratings. The page now states the test result and the file
  it was computed from.
- Statements that nothing on the page supported were removed, such as a loss of culinary innovation, or stews in
  winter and renewal in spring. The seasonal texts now list the terms shown by the chart, by peak season.

## Structure

- Local files replace a private remote storage. A synthetic sample makes the application usable without the real
  data.
- Unused code, duplicates, archives, deployment scripts and notebooks were removed, and two packages were merged
  into one.
- Tests that only checked that functions were called were replaced with tests that check displayed values.
- The code is now in English. The interface remains available in English and French.
