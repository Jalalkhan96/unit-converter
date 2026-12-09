"""Command-line interface for unit-converter.

Usage examples::

    unit-converter 5 km mi
    unit-converter 100 c f
    unit-converter --precision 2 1 mi km
    unit-converter --list
    unit-converter --json 2.5 kg lb
    unit-converter --file conversions.txt
    echo "5 km mi" | unit-converter
"""

from __future__ import annotations

import argparse
import json
import sys

from .converter import ConversionError, convert, list_units, normalise_unit

__all__ = ["main", "build_parser", "convert_line", "format_result"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unit-converter",
        description="Convert between length, weight and temperature units.",
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        help="one conversion: VALUE FROM_UNIT TO_UNIT "
             "(reads lines of the same form from stdin when omitted)",
    )
    parser.add_argument(
        "--file",
        metavar="PATH",
        help="read conversions from a file (one per line: VALUE FROM_UNIT TO_UNIT)",
    )
    parser.add_argument(
        "--precision",
        type=int,
        default=4,
        help="decimal places in the result (default: 4)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print each result as a JSON object",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list the supported units per category and exit",
    )
    return parser


def format_result(value: float, from_unit: str, to_unit: str,
                  result: float, precision: int) -> str:
    """Format one conversion as ``"<value> <from> = <result> <to>"``."""
    return (
        f"{value:g} {normalise_unit(from_unit)} = "
        f"{result:.{precision}f} {normalise_unit(to_unit)}"
    )


def convert_line(line: str, precision: int, as_json: bool) -> str:
    """Convert one ``"VALUE FROM_UNIT TO_UNIT"`` line and format the result.

    Raises ConversionError for a malformed line or an impossible conversion.
    """
    parts = line.split()
    if len(parts) != 3:
        raise ConversionError(
            f"expected 'VALUE FROM_UNIT TO_UNIT', got: {line!r}"
        )
    raw_value, from_unit, to_unit = parts
    try:
        value = float(raw_value)
    except ValueError:
        raise ConversionError(f"not a number: {raw_value!r}") from None
    result = convert(value, from_unit, to_unit)
    if as_json:
        return json.dumps({
            "value": value,
            "from": normalise_unit(from_unit),
            "to": normalise_unit(to_unit),
            "result": round(result, precision),
        })
    return format_result(value, from_unit, to_unit, result, precision)


def _read_lines(args: argparse.Namespace) -> list[str]:
    """Collect the conversion lines from --file, argv, or stdin."""
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as handle:
                return [line.strip() for line in handle]
        except OSError as exc:
            raise ConversionError(f"cannot read file {args.file!r}: {exc}") from None
    if args.inputs:
        return [" ".join(args.inputs)]
    return [line.strip() for line in sys.stdin]


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.precision < 0:
        parser.error("--precision must be 0 or more")
    if args.list:
        for category, units in list_units().items():
            print(f"{category}: {', '.join(units)}")
        return 0
    try:
        lines = _read_lines(args)
    except ConversionError as exc:
        print(f"unit-converter: error: {exc}", file=sys.stderr)
        return 1
    exit_code = 0
    for line in lines:
        if not line or line.startswith("#"):
            continue
        try:
            print(convert_line(line, args.precision, args.json))
        except ConversionError as exc:
            print(f"unit-converter: error: {exc}", file=sys.stderr)
            exit_code = 1
    if not any(line.strip() and not line.strip().startswith("#") for line in lines):
        print("unit-converter: error: no conversions given", file=sys.stderr)
        return 1
    return exit_code
