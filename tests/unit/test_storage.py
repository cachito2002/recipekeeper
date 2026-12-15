import pytest

from recipekeeper.storage import RecipeStore, build_recipe_json, parse_amount, slugify


def test_slugify():
    assert slugify("Grandma's Apple Pie!") == "grandma-s-apple-pie"
    assert slugify("   ") == "recipe"


@pytest.mark.parametrize("text, expected", [("2", 2), ("1.5", 1.5), ("1/2", 0.5), ("1 1/2", 1.5), ("", 0)])
def test_parse_amount(text, expected):
    assert parse_amount(text) == expected


def test_parse_amount_rejects_garbage():
    with pytest.raises(ValueError):
        parse_amount("a lot")


def test_store_loads_seed_recipes(recipes_dir):
    store = RecipeStore(recipes_dir)
    alfredo = store.get("alfredo-sauce")
    assert alfredo["title"] == "Alfredo Sauce"
    assert alfredo["servings"] == 6
    assert alfredo["directions"][0].startswith("Boil the fettuccine")  # step number stripped


def test_store_get_rejects_path_traversal(recipes_dir):
    assert RecipeStore(recipes_dir).get("../secrets") is None


def test_search_by_ingredient_and_category(recipes_dir):
    store = RecipeStore(recipes_dir)
    assert [r["slug"] for r in store.search("fettuccine")] == ["alfredo-sauce"]
    assert {r["slug"] for r in store.search(category="cookies")} == {
        "cake-mix-cookies", "chocolate-chip-cookies"}


VALID_FORM = {
    "title": "Toast", "servings": "2", "categories": "Breakfast, Quick",
    "ingredients": "2 | | bread slices |\n1 1/2 | tbsp | butter | softened",
    "directions": "Toast the bread.\nSpread the butter.",
}


def test_build_recipe_json_valid():
    data, errors = build_recipe_json(VALID_FORM)
    assert errors == []
    assert data["overview"]["categories"] == ["Breakfast", "Quick"]
    assert data["ingredients"]["butter"] == {"amount": 1.5, "unit": "tbsp", "note": "softened"}


def test_build_recipe_json_reports_errors():
    _, errors = build_recipe_json({"title": "", "servings": "0", "ingredients": "x | cup | |"})
    assert len(errors) == 4  # title, servings, ingredient name, directions


def test_add_creates_unique_slugs(recipes_dir):
    store = RecipeStore(recipes_dir)
    data, _ = build_recipe_json(VALID_FORM)
    assert store.add(data) == "toast"
    assert store.add(data) == "toast-2"
