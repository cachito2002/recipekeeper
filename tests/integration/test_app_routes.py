"""Integration tests: exercise the full Flask app (routing, templates,
storage on disk, scaling) through HTTP requests with the test client."""


def test_home_lists_recipes(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Alfredo Sauce" in res.data
    assert b"Chocolate Chip Cookies" in res.data


def test_search_filters_results(client):
    res = client.get("/?q=pancake")
    assert b"Buttermilk Pancakes" in res.data
    assert b"Alfredo Sauce" not in res.data


def test_recipe_page_scales_ingredients(client):
    res = client.get("/recipes/alfredo-sauce?servings=12")
    assert res.status_code == 200
    assert b"for 12 servings" in res.data
    assert b"3/4 cup" in res.data   # 6 tbsp butter doubled = 12 tbsp = 3/4 cup


def test_invalid_servings_shows_error(client):
    res = client.get("/recipes/alfredo-sauce?servings=abc")
    assert res.status_code == 200
    assert b"Servings must be a whole number." in res.data


def test_unknown_recipe_is_404(client):
    res = client.get("/recipes/does-not-exist")
    assert res.status_code == 404
    assert b"Recipe not found" in res.data


def test_add_recipe_then_view_it(client):
    res = client.post("/new", data={
        "title": "Garlic Bread", "servings": "4", "categories": "Side",
        "ingredients": "1 | | baguette |\n4 | tbsp | butter | melted",
        "directions": "Slice the bread.\nBrush with butter and bake.",
    })
    assert res.status_code == 302
    page = client.get(res.headers["Location"])
    assert b"Garlic Bread" in page.data
    assert client.get("/recipes/garlic-bread?servings=8").data.count(b"1/2 cup") == 1


def test_add_recipe_validation_errors(client):
    res = client.post("/new", data={"title": "", "servings": "4"})
    assert res.status_code == 400
    assert b"Title is required." in res.data


def test_api_scaled_recipe(client):
    res = client.get("/api/recipes/chocolate-chip-cookies?servings=48")
    assert res.status_code == 200
    body = res.get_json()
    assert body["servings"] == 48
    butter = next(i for i in body["ingredients"] if i["name"] == "Butter")
    assert butter["display"] == "2 cups"


def test_api_errors(client):
    assert client.get("/api/recipes/nope").status_code == 404
    assert client.get("/api/recipes/alfredo-sauce?servings=500").status_code == 400


def test_health(client):
    assert client.get("/health").get_json()["status"] == "ok"
