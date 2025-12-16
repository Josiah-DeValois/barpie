import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")

from barpie import barpie
from barpie.utils import resolve_data


def test_values_and_categories_must_align():
    with pytest.raises(ValueError):
        barpie(categories=["A"], values=[1, 2])


def test_percents_must_sum_to_one_hundred():
    with pytest.raises(ValueError):
        barpie(categories=["A", "B"], values=[1, 2], percents=[30, 30])


def test_resolve_data_accepts_ratio_percents():
    data = resolve_data(
        categories=["A", "B"],
        values=[3, 1],
        percents=[0.75, 0.25],
    )
    assert np.isclose(np.sum(data.percents), 100.0)


def test_invalid_highlight_name():
    with pytest.raises(ValueError):
        barpie(categories=["A", "B"], values=[1, 2], highlight="Z")
