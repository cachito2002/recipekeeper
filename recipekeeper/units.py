"""Unit handling: normalizing unit names, converting volumes, and
formatting amounts the way a cook would write them (1 1/2 cups).

Ported from the original recipe.py conversion logic (convert_to_tsp,
convert_to_nearest, standardize_units).
"""
from fractions import Fraction

# How many teaspoons are in one of each volume unit
TSP_PER_UNIT = {
    "tsp": 1,
    "tbsp": 3,
    "cup": 48,
    "pt": 96,
    "qt": 192,
    "gal": 768,
}

ALIASES = {
    "tsp": ["tsp", "t", "teaspoon", "teaspoons"],
    "tbsp": ["tbsp", "tbs", "tbl", "T", "tablespoon", "tablespoons"],
    "cup": ["cup", "cups", "c"],
    "pt": ["pt", "pint", "pints"],
    "qt": ["qt", "quart", "quarts"],
    "gal": ["gal", "gallon", "gallons"],
}

_LOOKUP = {}
for canonical, names in ALIASES.items():
    for name in names:
        # "T" (capital) means tablespoon, "t" means teaspoon; everything else is case-insensitive
        _LOOKUP[name if name in ("T", "t") else name.lower()] = canonical

LABELS = {
    "tsp": ("tsp", "tsp"),
    "tbsp": ("tbsp", "tbsp"),
    "cup": ("cup", "cups"),
    "pt": ("pint", "pints"),
    "qt": ("quart", "quarts"),
    "gal": ("gallon", "gallons"),
}


def standardize_unit(unit):
    """Return the canonical unit name (e.g. 'Tablespoons' -> 'tbsp').

    Units we don't know (box, stick, lb) are returned trimmed but unchanged.
    """
    if unit is None:
        return ""
    cleaned = str(unit).strip().rstrip(".")
    if cleaned in ("T", "t"):
        return _LOOKUP[cleaned]
    return _LOOKUP.get(cleaned.lower(), cleaned)


def is_volume(unit):
    return standardize_unit(unit) in TSP_PER_UNIT


def to_tsp(amount, unit):
    """Convert an amount of a volume unit to teaspoons."""
    canonical = standardize_unit(unit)
    if canonical not in TSP_PER_UNIT:
        raise ValueError(f"'{unit}' is not a volume unit")
    return amount * TSP_PER_UNIT[canonical]


def best_volume_unit(tsp):
    """Pick the most readable unit for a number of teaspoons.

    Returns (amount, canonical_unit).
    """
    if tsp >= TSP_PER_UNIT["gal"]:
        unit = "gal"
    elif tsp >= TSP_PER_UNIT["qt"]:
        unit = "qt"
    elif tsp >= TSP_PER_UNIT["cup"] / 4:  # 1/4 cup reads better than 4 tbsp
        unit = "cup"
    elif tsp >= TSP_PER_UNIT["tbsp"]:
        unit = "tbsp"
    else:
        unit = "tsp"
    return tsp / TSP_PER_UNIT[unit], unit


def format_amount(amount):
    """Format a number as a kitchen-friendly mixed fraction (nearest 1/8).

    1.5 -> '1 1/2', 0.333 -> '3/8', 2 -> '2'
    """
    if amount <= 0:
        return ""
    frac = Fraction(round(amount * 8), 8)
    if frac == 0:
        frac = Fraction(1, 8)  # never show 0 for a real ingredient
    whole, remainder = divmod(frac.numerator, frac.denominator)
    if remainder == 0:
        return str(whole)
    part = f"{remainder}/{frac.denominator}"
    return f"{whole} {part}" if whole else part


def unit_label(unit, amount):
    """Human label for a unit, pluralized when needed."""
    canonical = standardize_unit(unit)
    if canonical in LABELS:
        singular, plural = LABELS[canonical]
        return singular if amount <= 1 else plural
    return canonical
