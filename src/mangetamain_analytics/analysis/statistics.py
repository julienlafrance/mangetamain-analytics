"""Statistical tools shared by the analyses."""

from dataclasses import dataclass

import numpy as np
import polars as pl
import statsmodels.api as sm
from scipy import stats

SIGNIFICANCE = 0.05


@dataclass(frozen=True)
class Regression:
    """Weighted straight line: ``fitted`` holds its value at each input point."""

    slope: float
    intercept: float
    r2: float
    p_value: float
    fitted: np.ndarray


def weighted_regression(x, y, weights, lags: int = 0) -> Regression:
    """Weighted least squares of ``y`` on ``x``; the p-value is that of the slope.

    With ``lags``, the p-value allows for correlated errors up to that many points apart (Newey-West).

    A constant ``y`` gives a flat line that explains nothing: R² 0 and p-value 1.
    """
    if np.ptp(np.asarray(y, dtype=float)) == 0:
        return Regression(0.0, float(y[0]), 0.0, 1.0, np.full(len(y), float(y[0])))
    design = sm.add_constant(np.asarray(x, dtype=float))
    model = sm.WLS(np.asarray(y, dtype=float), design, weights=np.asarray(weights, dtype=float))
    fit = model.fit(**_errors(lags))
    return Regression(
        slope=fit.params[1],
        intercept=fit.params[0],
        r2=fit.rsquared,
        p_value=fit.pvalues[1],
        fitted=fit.predict(design),
    )


def _errors(lags: int) -> dict:
    """Options of statsmodels for the standard errors: independent points, or Newey-West."""
    return {"cov_type": "HAC", "cov_kwds": {"maxlags": lags}, "use_t": True} if lags else {}


def mean_half_width(values, weights, lags: int = 0) -> float:
    """Half-width of the 95% interval of a weighted mean; ``lags`` as in ``weighted_regression``."""
    fit = sm.WLS(np.asarray(values, dtype=float), np.ones(len(values)), weights=weights).fit(**_errors(lags))
    return 1.96 * fit.bse[0]


def weighted_mean_and_spread(values, weights) -> tuple[float, float]:
    """Weighted mean, and weighted standard deviation around it."""
    mean = np.average(values, weights=weights)
    return mean, np.sqrt(np.average((np.asarray(values) - mean) ** 2, weights=weights))


def weighted_spearman(x, y, weights) -> float:
    """Weighted Spearman rank correlation."""
    covariance = np.cov(stats.rankdata(x), stats.rankdata(y), aweights=weights)
    return covariance[0, 1] / np.sqrt(covariance[0, 0] * covariance[1, 1])


def kruskal_p(df: pl.DataFrame, measure: str, by: str) -> float:
    """p-value of the Kruskal-Wallis test of ``measure`` between the groups of ``by``."""
    groups = [group[measure].to_numpy() for group in df.partition_by(by)]
    return stats.kruskal(*groups).pvalue


def presence_p(present: list[int], totals: list[int]) -> float:
    """p-value of the Chi-squared test of presence against group.

    ``present`` counts the recipes of each group that hold a term, out of ``totals`` recipes.
    """
    absent = [total - count for count, total in zip(present, totals, strict=True)]
    return stats.chi2_contingency([present, absent]).pvalue


def holm(p_values) -> np.ndarray:
    """p-values adjusted for their number by Holm's method, in the order given.

    The smallest of n p-values is multiplied by n, the next one by n - 1, and so on. An adjusted value is
    never below the one before it, nor above 1.
    """
    p_values = np.asarray(p_values, dtype=float)
    order = np.argsort(p_values)
    scaled = p_values[order] * np.arange(len(p_values), 0, -1)
    adjusted = np.empty_like(p_values)
    adjusted[order] = np.minimum(np.maximum.accumulate(scaled), 1)
    return adjusted
