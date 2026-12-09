"""unit-converter: convert between length, weight and temperature units.

Convert values between common units — metres/kilometres/miles/feet/inches/
centimetres, kilograms/grams/pounds/ounces, and Celsius/Fahrenheit/Kelvin.
"""

from __future__ import annotations

__version__ = "1.0.0"

from .converter import (
    ConversionError,
    convert,
    convert_temperature,
    list_units,
    normalise_unit,
    units_for,
)

__all__ = [
    "__version__",
    "ConversionError",
    "convert",
    "convert_temperature",
    "list_units",
    "normalise_unit",
    "units_for",
]
