"""Prepared samples and helpers that drive the application, shared by all tests."""

import base64
import functools
import json
import os
from pathlib import Path
from unittest import mock

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

import mangetamain_analytics
from mangetamain_analytics.data.preparation import prepare
from mangetamain_analytics.data.sample import make_sample

MAIN = Path(mangetamain_analytics.__file__).parent / "main.py"
PAGES = ["trends", "seasonality", "weekend", "ratings"]


@functools.cache
def open_page(folder: Path, page: str, language: str = "en") -> AppTest:
    """Really run the application on ``folder`` and open one page."""
    app = AppTest.from_file(str(MAIN), default_timeout=120)
    app.session_state["language"] = language
    app.session_state["current_page"] = page
    with mock.patch.dict(os.environ, {"DATA_DIR": str(folder)}):
        return app.run()


def _decode(item):
    """Turn the arrays that Plotly encodes in binary into lists of numbers."""
    if isinstance(item, dict):
        if "bdata" in item:
            values = np.frombuffer(base64.b64decode(item["bdata"]), dtype=item["dtype"])
            if "shape" in item:
                values = values.reshape([int(n) for n in str(item["shape"]).split(",")])
            return values.tolist()
        return {key: _decode(value) for key, value in item.items()}
    return [_decode(value) for value in item] if isinstance(item, list) else item


def charts(app: AppTest) -> list[list[dict]]:
    """Traces of each chart of the page, in display order."""
    return [_decode(json.loads(g.proto.spec))["data"] for g in app.main.get("plotly_chart")]


def bars(trace: dict) -> dict:
    """Label -> value for a bar trace, vertical or horizontal."""
    if trace.get("orientation") == "h":
        return dict(zip(trace["y"], trace["x"], strict=True))
    return dict(zip(trace["x"], trace["y"], strict=True))


def metrics(app: AppTest) -> dict[str, str]:
    """Label -> displayed value (the first one if a label is repeated)."""
    result: dict[str, str] = {}
    for metric in app.main.metric:
        result.setdefault(metric.label, metric.value)
    return result


def _sample(folder: Path, with_effects: bool) -> Path:
    make_sample(folder, seed=42, with_effects=with_effects)
    prepare(folder)
    return folder


@pytest.fixture(scope="session")
def with_effects(tmp_path_factory) -> Path:
    """Sample with the known effects written in."""
    return _sample(tmp_path_factory.mktemp("effects"), True)


@pytest.fixture(scope="session")
def without_effects(tmp_path_factory) -> Path:
    """Negative control: same kind of data, no effect written in."""
    return _sample(tmp_path_factory.mktemp("control"), False)
