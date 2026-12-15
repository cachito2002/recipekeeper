import pytest

from recipekeeper.units import (
    best_volume_unit, format_amount, is_volume, standardize_unit, to_tsp, unit_label,
)


@pytest.mark.parametrize("raw, expected", [
    ("tbsp", "tbsp"), ("Tablespoons", "tbsp"), ("tbs", "tbsp"), ("T", "tbsp"),
    ("t", "tsp"), ("teaspoon", "tsp"), ("c", "cup"), ("Cups", "cup"),
    ("pint", "pt"), ("quarts", "qt"), ("gal.", "gal"),
])
def test_standardize_unit_known_units(raw, expected):
    assert standardize_unit(raw) == expected


def test_standardize_unit_keeps_unknown_units():
    assert standardize_unit(" box ") == "box"
    assert standardize_unit("lb") == "lb"
    assert standardize_unit(None) == ""


def test_is_volume():
    assert is_volume("cups")
    assert not is_volume("lb")
    assert not is_volume("")


def test_to_tsp_conversions():
    assert to_tsp(1, "tbsp") == 3
    assert to_tsp(1, "cup") == 48
    assert to_tsp(2, "qt") == 384
    assert to_tsp(1, "gallon") == 768


def test_to_tsp_rejects_non_volume():
    with pytest.raises(ValueError):
        to_tsp(1, "lb")


@pytest.mark.parametrize("tsp, expected", [
    (1, (1, "tsp")),
    (6, (2, "tbsp")),
    (12, (0.25, "cup")),     # 4 tbsp reads better as 1/4 cup
    (72, (1.5, "cup")),
    (192, (1, "qt")),
    (1536, (2, "gal")),
])
def test_best_volume_unit(tsp, expected):
    assert best_volume_unit(tsp) == expected


@pytest.mark.parametrize("amount, expected", [
    (2, "2"), (1.5, "1 1/2"), (0.25, "1/4"), (0.333, "3/8"), (2.75, "2 3/4"),
    (0.01, "1/8"), (0, ""),
])
def test_format_amount(amount, expected):
    assert format_amount(amount) == expected


def test_unit_label_pluralizes():
    assert unit_label("c", 1) == "cup"
    assert unit_label("c", 2) == "cups"
    assert unit_label("tbsp", 4) == "tbsp"
    assert unit_label("lb", 2) == "lb"
