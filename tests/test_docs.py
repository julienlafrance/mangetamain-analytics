"""The documentation only quotes figures that a command produces, and its links are valid."""

import re
from pathlib import Path

from conftest import metrics, open_page
from mangetamain_analytics.findings import render

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
FINDINGS = (ROOT / "docs" / "findings.md").read_text(encoding="utf-8")


def weekend_rows() -> dict[str, list[str]]:
    """Weekday, weekend, gap, p-value and adjusted p-value of each measure in the findings."""
    section = FINDINGS.split("## Weekdays against weekends")[1].split("Largest")[0]
    rows = re.findall(r"^\| ([A-Z].+?) \| (\d.*) \|$", section, flags=re.M)
    return {measure: cells.split(" | ") for measure, cells in rows}


def test_readme_demo_figures_are_those_of_the_demo(with_effects):
    shown = metrics(open_page(with_effects, "weekend"))
    weekday, weekend = shown["Weekday (recipes/day)"], shown["Weekend (recipes/day)"]
    assert f"{weekday} recipes per weekday against {weekend} per weekend day" in " ".join(README.split())


def test_readme_full_figures_are_in_the_findings():
    weekday, weekend = re.search(r"\| Recipes posted per day \| ([\d.]+) \| ([\d.]+) \|", README).groups()
    assert f"**{weekday} recipes per weekday** against **{weekend} per weekend day**" in FINDINGS
    rows = re.findall(
        r"^\| (.+?) \| ([\d.]+) \| ([\d.]+) \| (\S+) \(Welch\) \| (\S+) \|$", README, flags=re.M
    )
    assert len(rows) == 4
    for measure, on_weekdays, on_weekends, p_value, adjusted in rows:
        found = weekend_rows()[measure]
        assert (on_weekdays, on_weekends, p_value, adjusted) == (*found[:2], *found[3:])
    quotes = {
        r"([\d,]+) recipes after cleaning": "{} kept",
        r"peaks in 2007 \(([\d,]+) recipes\)": "**2007** with {} recipes",
        r"\((-[\d.]+) min per year\)": "| Preparation time (min) | {} |",
        r"use of a tag is ([\d.]+) points": "`main-dish` (-{} points)",
        r"although ([\d.]+)% of them": "but {}% of them come from 1%",
        r"spring has ([\d.]+)% more": "| +{}% | 41.9 |",
        r"trend \(p = ([\d.]+)\)": "| Trend p-value | {} |",
        r"goes down by ([\d.]+) points per year": "| -{} |",
        r"per year \(p = ([\d.]+)\), but": "| {} |",
        r"p-value is ([\d.]+)\. The page": "(p = {}) |",
    }
    text = " ".join(README.split())
    for quoted, expected in quotes.items():
        assert expected.format(re.search(quoted, text)[1]) in FINDINGS, quoted


def test_readme_statements_hold_in_the_findings():
    rows = weekend_rows()
    assert len(rows) == 11
    assert [measure for measure, row in rows.items() if float(row[4]) < 0.05] == ["Protein (% daily value)"]
    gaps = {measure: abs(float(row[2].rstrip("%"))) for measure, row in rows.items()}
    widest = max(gaps, key=gaps.get)
    assert f"largest relative gap is {gaps[widest]}% ({widest.split()[0].lower()}," in " ".join(
        README.split()
    )
    slopes = dict(re.findall(r"^\| (Steps|Ingredients) \| ([+-][\d.]+) \|", FINDINGS, flags=re.M))
    assert all(float(slope) > 0 for slope in slopes.values())
    seasons = re.findall(
        r"^\| (Winter|Spring|Summer|Autumn) \|.*\| ([\d.]+) \| (\d+) \|$", FINDINGS, flags=re.M
    )
    assert max(seasons, key=lambda s: float(s[1]))[0] == max(seasons, key=lambda s: int(s[2]))[0] == "Autumn"


def test_findings_agree_with_the_pages(with_effects):
    """Same figures from the findings command and from the weekend and trends pages."""
    text = render(with_effects)
    shown = metrics(open_page(with_effects, "weekend"))
    assert f"**{shown['Weekday (recipes/day)']} recipes per weekday**" in text
    assert "Findings on the synthetic sample" in text
    assert "Figures of the original version" not in text
    slope = float(metrics(open_page(with_effects, "trends"))["Slope of the average"].split()[0])
    assert f"| Preparation time (min) | {slope:+.2f} |" in text


def test_links_point_to_existing_files_and_sections():
    for page in (ROOT / "README.md", *(ROOT / "docs").glob("*.md")):
        for target in re.findall(r"\]\((?!https?://)([^)]+)\)", page.read_text(encoding="utf-8")):
            path, _, anchor = target.partition("#")
            file = page.parent / path if path else page
            assert file.exists(), (page.name, target)
            if anchor:
                titles = re.findall(r"^#+ (.+)$", file.read_text(encoding="utf-8"), flags=re.M)
                slugs = [re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-") for title in titles]
                assert anchor in slugs, (page.name, target)
