"""Loading, parsing and saving recipes stored as JSON files."""
import json
import re
from fractions import Fraction
from pathlib import Path

_STEP_NUMBER = re.compile(r"^\s*\d+[.)]\s*")


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "recipe"


def parse_amount(text):
    """Parse '2', '1.5', '1/2' or '1 1/2' into a float. Blank -> 0."""
    text = (text or "").strip()
    if not text:
        return 0.0
    try:
        return float(sum(Fraction(part) for part in text.split()))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"'{text}' is not a valid amount") from exc


def normalize(data, slug):
    """Turn the JSON file format into the shape the app uses."""
    overview = data.get("overview", {})
    ingredients = [
        {
            "name": name,
            "amount": details.get("amount") or 0,
            "unit": (details.get("unit") or "").strip(),
            "note": (details.get("note") or "").strip(),
        }
        for name, details in data.get("ingredients", {}).items()
    ]
    return {
        "slug": slug,
        "title": overview.get("title", slug.replace("-", " ").title()),
        "course": overview.get("courses", ""),
        "categories": overview.get("categories", []),
        "source": overview.get("source", ""),
        "servings": overview.get("serving-size") or 1,
        "prep_time": overview.get("preparation-time", ""),
        "cook_time": overview.get("cooking-time", ""),
        "ingredients": ingredients,
        "directions": [_STEP_NUMBER.sub("", step) for step in data.get("directions", [])],
        "notes": data.get("notes", ""),
    }


def build_recipe_json(form):
    """Validate the 'new recipe' form and build the JSON file contents.

    Ingredient lines look like:  amount | unit | name | note
    Returns (data, errors).
    """
    errors = []
    title = (form.get("title") or "").strip()
    if not title:
        errors.append("Title is required.")

    try:
        servings = int(form.get("servings") or 0)
        if servings < 1:
            raise ValueError
    except ValueError:
        errors.append("Servings must be a whole number of at least 1.")
        servings = 1

    ingredients = {}
    lines = [l for l in (form.get("ingredients") or "").splitlines() if l.strip()]
    if not lines:
        errors.append("Add at least one ingredient.")
    for number, line in enumerate(lines, start=1):
        parts = [p.strip() for p in line.split("|")]
        parts += [""] * (4 - len(parts))
        amount_text, unit, name, note = parts[:4]
        if not name:
            errors.append(f"Ingredient line {number} needs a name (amount | unit | name | note).")
            continue
        try:
            amount = parse_amount(amount_text)
        except ValueError as exc:
            errors.append(f"Ingredient line {number}: {exc}.")
            continue
        ingredients[slugify(name)] = {"amount": amount, "unit": unit, "note": note}

    directions = [l.strip() for l in (form.get("directions") or "").splitlines() if l.strip()]
    if not directions:
        errors.append("Add at least one direction.")

    categories = [c.strip() for c in (form.get("categories") or "").split(",") if c.strip()]

    data = {
        "overview": {
            "title": title,
            "courses": (form.get("course") or "").strip(),
            "categories": categories,
            "source": (form.get("source") or "").strip(),
            "serving-size": servings,
            "preparation-time": (form.get("prep_time") or "").strip(),
            "cooking-time": (form.get("cook_time") or "").strip(),
        },
        "ingredients": ingredients,
        "directions": directions,
        "notes": (form.get("notes") or "").strip(),
    }
    return data, errors


class RecipeStore:
    """Recipes are stored one JSON file per recipe in a directory."""

    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def _path(self, slug):
        return self.directory / f"{slug}.json"

    def all(self):
        recipes = []
        for path in sorted(self.directory.glob("*.json")):
            with path.open(encoding="utf-8") as f:
                recipes.append(normalize(json.load(f), path.stem))
        return sorted(recipes, key=lambda r: r["title"].lower())

    def get(self, slug):
        if not re.fullmatch(r"[a-z0-9-]+", slug or ""):
            return None
        path = self._path(slug)
        if not path.exists():
            return None
        with path.open(encoding="utf-8") as f:
            return normalize(json.load(f), slug)

    def search(self, query="", category=""):
        query = (query or "").strip().lower()
        category = (category or "").strip().lower()
        results = []
        for recipe in self.all():
            text = " ".join(
                [recipe["title"], recipe["course"], " ".join(recipe["categories"])]
                + [i["name"] for i in recipe["ingredients"]]
            ).lower()
            if query and query not in text:
                continue
            if category and category not in [c.lower() for c in recipe["categories"]]:
                continue
            results.append(recipe)
        return results

    def categories(self):
        found = {c for r in self.all() for c in r["categories"]}
        return sorted(found, key=str.lower)

    def add(self, data):
        """Save a new recipe and return its slug (unique)."""
        base = slugify(data["overview"]["title"])
        slug, n = base, 2
        while self._path(slug).exists():
            slug, n = f"{base}-{n}", n + 1
        with self._path(slug).open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return slug
