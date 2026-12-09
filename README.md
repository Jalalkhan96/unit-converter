# unit-converter

Convert between length, weight and temperature units — from the command
line, a file, or stdin. Zero dependencies, Python 3.9+.

## Install

```bash
pip install .
```

This installs the `unit-converter` command.

## Usage

```bash
# Length
unit-converter 5 km mi
# 5 km = 3.1069 mi

unit-converter 12 in ft
# 12 in = 1.0000 ft

# Weight
unit-converter 2.5 kg lb
# 2.5 kg = 5.5116 lb

# Temperature
unit-converter 100 c f
# 100 c = 212.0000 f

unit-converter 0 k c
# 0 k = -273.1500 c

# More decimal places
unit-converter --precision 2 1 mi km
# 1 mi = 1.61 km

# Friendly unit names work too (case-insensitive)
unit-converter 1 mile kilometers
# 1 mi = 1.6093 km

# Machine-readable output
unit-converter --json 100 c f
# {"value": 100.0, "from": "c", "to": "f", "result": 212.0}

# Several conversions from a file (one "VALUE FROM TO" per line;
# blank lines and lines starting with # are skipped)
unit-converter --file conversions.txt

# ... or from stdin
echo "5 km mi" | unit-converter

# List the supported units
unit-converter --list
# length: m, km, mi, ft, in, cm
# weight: kg, g, lb, oz
# temperature: c, f, k
```

Converting between categories (for example metres to kilograms) is an
error, and the exit code is 1. A bad line in a file or on stdin is reported
and skipped; the other lines still convert.

## Supported units

| Category    | Units                         |
| ----------- | ----------------------------- |
| Length      | m, km, mi, ft, in, cm         |
| Weight      | kg, g, lb, oz                 |
| Temperature | c, f, k                       |

Long names are accepted as well: `metre`/`meter`, `kilometre`/`kilometer`,
`mile`, `foot`/`feet`, `inch`, `centimetre`/`centimeter`, `kilogram`,
`gram`, `pound`, `ounce`, `celsius`, `fahrenheit`, `kelvin`.

## Tests

```bash
python -m pytest
```

## License

MIT — see [LICENSE](LICENSE).
