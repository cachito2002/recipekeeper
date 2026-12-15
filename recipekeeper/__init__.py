"""RecipeKeeper: store recipes and scale them to any number of servings."""
import os
from pathlib import Path

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

from .scaling import scale_recipe
from .storage import RecipeStore, build_recipe_json

DEFAULT_RECIPES_DIR = Path(__file__).resolve().parent.parent / "recipes"
MAX_SERVINGS = 100


def parse_servings(value, default):
    """Read ?servings= from the URL. Returns (servings, error_message)."""
    if value in (None, ""):
        return default, None
    try:
        servings = int(value)
    except ValueError:
        return default, "Servings must be a whole number."
    if not 1 <= servings <= MAX_SERVINGS:
        return default, f"Servings must be between 1 and {MAX_SERVINGS}."
    return servings, None


def create_app(config=None):
    app = Flask(__name__)
    app.config["RECIPES_DIR"] = os.environ.get("RECIPES_DIR", str(DEFAULT_RECIPES_DIR))
    app.config["APP_VERSION"] = os.environ.get("APP_VERSION", "dev")
    if config:
        app.config.update(config)

    store = RecipeStore(app.config["RECIPES_DIR"])

    @app.context_processor
    def inject_version():
        return {"app_version": app.config["APP_VERSION"]}

    @app.get("/")
    def index():
        q = request.args.get("q", "")
        category = request.args.get("category", "")
        return render_template(
            "index.html",
            recipes=store.search(q, category),
            categories=store.categories(),
            q=q,
            category=category,
        )

    @app.get("/recipes/<slug>")
    def recipe_detail(slug):
        recipe = store.get(slug)
        if recipe is None:
            abort(404)
        servings, error = parse_servings(request.args.get("servings"), recipe["servings"])
        return render_template(
            "recipe.html",
            recipe=recipe,
            servings=servings,
            ingredients=scale_recipe(recipe, servings),
            error=error,
            max_servings=MAX_SERVINGS,
        )

    @app.route("/new", methods=["GET", "POST"])
    def new_recipe():
        if request.method == "GET":
            return render_template("new.html", form={}, errors=[])
        data, errors = build_recipe_json(request.form)
        if errors:
            return render_template("new.html", form=request.form, errors=errors), 400
        slug = store.add(data)
        return redirect(url_for("recipe_detail", slug=slug))

    # ---- JSON API ----
    @app.get("/api/recipes")
    def api_recipes():
        return jsonify(
            [
                {"slug": r["slug"], "title": r["title"], "servings": r["servings"],
                 "categories": r["categories"]}
                for r in store.search(request.args.get("q", ""))
            ]
        )

    @app.get("/api/recipes/<slug>")
    def api_recipe(slug):
        recipe = store.get(slug)
        if recipe is None:
            return jsonify({"error": "recipe not found"}), 404
        servings, error = parse_servings(request.args.get("servings"), recipe["servings"])
        if error:
            return jsonify({"error": error}), 400
        return jsonify(
            {
                "slug": recipe["slug"],
                "title": recipe["title"],
                "original_servings": recipe["servings"],
                "servings": servings,
                "ingredients": scale_recipe(recipe, servings),
                "directions": recipe["directions"],
            }
        )

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "version": app.config["APP_VERSION"]})

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    return app
