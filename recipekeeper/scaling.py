"""Scale a recipe to a new number of servings.

Ported from the original recipe_multi() functions.
"""
from .units import best_volume_unit, format_amount, is_volume, to_tsp, unit_label


def pretty_name(name):
    """'salted-butter' -> 'Salted butter'"""
    words = name.replace("-", " ").replace("_", " ").strip()
    return words[:1].upper() + words[1:]


def scale_factor(original_servings, target_servings):
    if original_servings <= 0:
        raise ValueError("original servings must be positive")
    if target_servings <= 0:
        raise ValueError("target servings must be positive")
    return target_servings / original_servings


def scale_ingredient(ingredient, factor):
    """Scale one ingredient dict {name, amount, unit, note}.

    Volume units are converted to the most readable unit after scaling
    (e.g. 12 tbsp -> 3/4 cup). Other units (lb, box, stick) are kept.
    """
    amount = (ingredient.get("amount") or 0) * factor
    unit = (ingredient.get("unit") or "").strip()
    note = (ingredient.get("note") or "").strip()

    if amount and unit and is_volume(unit):
        amount, unit = best_volume_unit(to_tsp(amount, unit))

    display_amount = format_amount(amount)
    display_unit = unit_label(unit, amount) if unit else ""

    return {
        "name": pretty_name(ingredient["name"]),
        "amount": round(amount, 4),
        "unit": display_unit,
        "note": note,
        "display": " ".join(p for p in [display_amount, display_unit] if p),
    }


def scale_recipe(recipe, target_servings=None):
    """Return a list of scaled ingredients for the given servings."""
    original = recipe["servings"]
    target = original if target_servings is None else target_servings
    factor = scale_factor(original, target)
    return [scale_ingredient(ing, factor) for ing in recipe["ingredients"]]
