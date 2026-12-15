import pytest

from recipekeeper.scaling import pretty_name, scale_factor, scale_ingredient, scale_recipe

RECIPE = {
    "servings": 4,
    "ingredients": [
        {"name": "flour", "amount": 2, "unit": "cups", "note": ""},
        {"name": "salted-butter", "amount": 6, "unit": "tbsp", "note": "softened"},
        {"name": "eggs", "amount": 2, "unit": "", "note": ""},
        {"name": "pasta", "amount": 1, "unit": "lb", "note": ""},
        {"name": "salt", "amount": 0, "unit": "", "note": "to taste"},
    ],
}


def test_pretty_name():
    assert pretty_name("salted-butter") == "Salted butter"


def test_scale_factor():
    assert scale_factor(4, 8) == 2
    assert scale_factor(4, 2) == 0.5


@pytest.mark.parametrize("original, target", [(0, 4), (4, 0), (4, -1)])
def test_scale_factor_rejects_bad_servings(original, target):
    with pytest.raises(ValueError):
        scale_factor(original, target)


def test_scale_recipe_default_keeps_amounts():
    scaled = scale_recipe(RECIPE)
    assert scaled[0]["display"] == "2 cups"
    assert scaled[2]["display"] == "2"


def test_scale_recipe_doubles():
    scaled = {i["name"]: i for i in scale_recipe(RECIPE, 8)}
    assert scaled["Flour"]["display"] == "1 quart"      # 4 cups -> 1 quart
    assert scaled["Salted butter"]["display"] == "3/4 cup"   # 12 tbsp -> 3/4 cup
    assert scaled["Eggs"]["display"] == "4"
    assert scaled["Pasta"]["display"] == "2 lb"         # non-volume units are kept


def test_scale_recipe_halves():
    scaled = {i["name"]: i for i in scale_recipe(RECIPE, 2)}
    assert scaled["Flour"]["display"] == "1 cup"
    assert scaled["Salted butter"]["display"] == "3 tbsp"


def test_to_taste_ingredients_have_no_amount():
    salt = scale_ingredient(RECIPE["ingredients"][4], 3)
    assert salt["display"] == ""
    assert salt["note"] == "to taste"
