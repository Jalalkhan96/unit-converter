"""Core conversion logic for unit-converter.

Length and weight convert through a base unit (metre / kilogram) with a
fixed factor per unit. Temperature converts through Celsius with the
standard formulae — it cannot use a plain factor, so it has its own path.
"""

from __future__ import annotations

__all__ = [
    "ConversionError",
    "convert",
    "convert_temperature",
    "list_units",
    "normalise_unit",
    "units_for",
]


class ConversionError(ValueError):
    """Raised when a conversion cannot be performed (unknown unit or a
    cross-category request such as metres to kilograms)."""


# Factors to the base unit of each category.
LENGTH_TO_METRE = {
    "m": 1.0,
    "km": 1000.0,
    "mi": 1609.344,
    "ft": 0.3048,
    "in": 0.0254,
    "cm": 0.01,
}

WEIGHT_TO_KILOGRAM = {
    "kg": 1.0,
    "g": 0.001,
    "lb": 0.45359237,
    "oz": 0.028349523125,
}

TEMPERATURE_UNITS = ("c", "f", "k")

# Friendly spellings accepted on the command line, mapped to the canonical
# short unit. Case-insensitive: "KM", "Miles", "FAHRENHEIT" all work.
_ALIASES = {
    # Length
    "metre": "m", "meter": "m", "metres": "m", "meters": "m",
    "kilometre": "km", "kilometer": "km", "kilometres": "km",
    "kilometers": "km", "kms": "km",
    "mile": "mi", "miles": "mi",
    "foot": "ft", "feet": "ft",
    "inch": "in", "inches": "in",
    "centimetre": "cm", "centimeter": "cm", "centimetres": "cm",
    "centimeters": "cm",
    # Weight
    "kilogram": "kg", "kilograms": "kg", "kgs": "kg",
    "gram": "g", "grams": "g", "gramme": "g", "grammes": "g",
    "pound": "lb", "pounds": "lb", "lbs": "lb",
    "ounce": "oz", "ounces": "oz",
    # Temperature
    "celsius": "c", "centigrade": "c",
    "fahrenheit": "f",
    "kelvin": "k",
}

_CATEGORIES = {
    "length": LENGTH_TO_METRE,
    "weight": WEIGHT_TO_KILOGRAM,
    "temperature": {unit: None for unit in TEMPERATURE_UNITS},
}


def normalise_unit(unit: str) -> str:
    """Return the canonical short form of a unit (case-insensitive).

    Raises ConversionError for an unknown unit.
    """
    key = unit.strip().lower()
    if key in LENGTH_TO_METRE or key in WEIGHT_TO_KILOGRAM or key in TEMPERATURE_UNITS:
        return key
    if key in _ALIASES:
        return _ALIASES[key]
    raise ConversionError(f"unknown unit: {unit!r}")


def category_of(unit: str) -> str:
    """Return the category ("length", "weight" or "temperature") of a unit."""
    unit = normalise_unit(unit)
    for name, table in _CATEGORIES.items():
        if unit in table:
            return name
    raise ConversionError(f"unknown unit: {unit!r}")  # pragma: no cover


def units_for(category: str) -> list[str]:
    """Return the units of a category, in display order.

    Raises ConversionError for an unknown category.
    """
    key = category.strip().lower()
    if key not in _CATEGORIES:
        raise ConversionError(
            f"unknown category: {category!r} "
            f"(choose from: {', '.join(_CATEGORIES)})"
        )
    return list(_CATEGORIES[key])


def list_units() -> dict[str, list[str]]:
    """Return every category with its units, in display order."""
    return {name: list(table) for name, table in _CATEGORIES.items()}


def convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    """Convert a temperature between Celsius, Fahrenheit and Kelvin."""
    src = normalise_unit(from_unit)
    dst = normalise_unit(to_unit)
    if src not in TEMPERATURE_UNITS or dst not in TEMPERATURE_UNITS:
        raise ConversionError(
            f"temperature conversion needs C, F or K units, "
            f"got {from_unit!r} -> {to_unit!r}"
        )
    if src == dst:
        return value
    # Via Celsius.
    if src == "f":
        celsius = (value - 32.0) * 5.0 / 9.0
    elif src == "k":
        celsius = value - 273.15
    else:
        celsius = value
    if dst == "f":
        return celsius * 9.0 / 5.0 + 32.0
    if dst == "k":
        return celsius + 273.15
    return celsius


def convert(value: float, from_unit: str, to_unit: str) -> float:
    """Convert ``value`` from ``from_unit`` to ``to_unit``.

    Both units must belong to the same category. Raises ConversionError for
    unknown units or a cross-category request.
    """
    src = normalise_unit(from_unit)
    dst = normalise_unit(to_unit)
    src_category = category_of(src)
    dst_category = category_of(dst)
    if src_category != dst_category:
        raise ConversionError(
            f"cannot convert {src_category} ({src}) to {dst_category} ({dst})"
        )
    if src_category == "temperature":
        return convert_temperature(value, src, dst)
    table = _CATEGORIES[src_category]
    return value * table[src] / table[dst]
