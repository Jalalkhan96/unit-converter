"""Tests for unit-converter: length, weight and temperature conversions."""

from __future__ import annotations

import json

import pytest

from unit_converter import (
    ConversionError,
    convert,
    convert_temperature,
    list_units,
    normalise_unit,
    units_for,
)
from unit_converter.cli import convert_line, main


# --- length ---------------------------------------------------------------

def test_length_kilometres_to_metres():
    assert convert(1, "km", "m") == 1000.0


def test_length_miles_to_kilometres():
    assert convert(1, "mi", "km") == pytest.approx(1.609344)


def test_length_kilometres_to_miles():
    assert convert(5, "km", "mi") == pytest.approx(3.106856, abs=1e-6)


def test_length_inches_to_feet():
    assert convert(12, "in", "ft") == pytest.approx(1.0)


def test_length_centimetres_to_metres():
    assert convert(100, "cm", "m") == pytest.approx(1.0)


def test_length_same_unit_is_identity():
    assert convert(42, "ft", "ft") == 42.0


# --- weight ---------------------------------------------------------------

def test_weight_kilograms_to_grams():
    assert convert(1, "kg", "g") == 1000.0


def test_weight_pounds_to_kilograms():
    assert convert(1, "lb", "kg") == pytest.approx(0.45359237)


def test_weight_ounces_to_pounds():
    assert convert(16, "oz", "lb") == pytest.approx(1.0)


def test_weight_grams_to_ounces():
    assert convert(100, "g", "oz") == pytest.approx(3.527396, abs=1e-6)


# --- temperature ----------------------------------------------------------

def test_temperature_celsius_to_fahrenheit():
    assert convert(0, "c", "f") == pytest.approx(32.0)
    assert convert(100, "c", "f") == pytest.approx(212.0)


def test_temperature_fahrenheit_to_celsius():
    assert convert(32, "f", "c") == pytest.approx(0.0)
    assert convert(212, "f", "c") == pytest.approx(100.0)


def test_temperature_celsius_to_kelvin():
    assert convert(0, "c", "k") == pytest.approx(273.15)


def test_temperature_kelvin_to_celsius():
    assert convert(0, "k", "c") == pytest.approx(-273.15)


def test_temperature_minus_forty_is_the_same():
    assert convert(-40, "c", "f") == pytest.approx(-40.0)
    assert convert(-40, "f", "c") == pytest.approx(-40.0)


def test_convert_temperature_direct():
    assert convert_temperature(100, "c", "f") == pytest.approx(212.0)
    assert convert_temperature(0, "k", "f") == pytest.approx(-459.67, abs=1e-6)


# --- aliases and listings -------------------------------------------------

def test_aliases_are_case_insensitive():
    assert normalise_unit("Kilometers") == "km"
    assert normalise_unit("MILES") == "mi"
    assert normalise_unit("Pounds") == "lb"
    assert normalise_unit("Fahrenheit") == "f"
    assert normalise_unit("metres") == "m"


def test_aliases_convert():
    assert convert(1, "mile", "kilometers") == pytest.approx(1.609344)


def test_units_for_categories():
    assert units_for("length") == ["m", "km", "mi", "ft", "in", "cm"]
    assert units_for("weight") == ["kg", "g", "lb", "oz"]
    assert units_for("temperature") == ["c", "f", "k"]


def test_list_units_has_all_categories():
    units = list_units()
    assert set(units) == {"length", "weight", "temperature"}
    assert len(units["length"]) == 6


# --- errors ----------------------------------------------------------------

def test_unknown_unit_raises():
    with pytest.raises(ConversionError, match="unknown unit"):
        convert(1, "parsec", "m")


def test_cross_category_raises():
    with pytest.raises(ConversionError, match="cannot convert"):
        convert(5, "m", "kg")


def test_units_for_unknown_category_raises():
    with pytest.raises(ConversionError, match="unknown category"):
        units_for("volume")


# --- CLI -------------------------------------------------------------------

def test_convert_line_formats_result():
    assert convert_line("5 km mi", 4, False) == "5 km = 3.1069 mi"


def test_convert_line_precision():
    assert convert_line("5 km mi", 2, False) == "5 km = 3.11 mi"


def test_convert_line_json():
    result = json.loads(convert_line("2.5 kg lb", 4, True))
    assert result == {"value": 2.5, "from": "kg", "to": "lb",
                      "result": pytest.approx(5.5116, abs=1e-4)}


def test_convert_line_bad_format_raises():
    with pytest.raises(ConversionError, match="expected 'VALUE"):
        convert_line("5 km", 4, False)


def test_convert_line_not_a_number_raises():
    with pytest.raises(ConversionError, match="not a number"):
        convert_line("five km mi", 4, False)


def test_main_single_conversion(capsys):
    assert main(["5", "km", "mi"]) == 0
    assert capsys.readouterr().out.strip() == "5 km = 3.1069 mi"


def test_main_list(capsys):
    assert main(["--list"]) == 0
    out = capsys.readouterr().out
    assert "length: m, km, mi, ft, in, cm" in out
    assert "weight: kg, g, lb, oz" in out
    assert "temperature: c, f, k" in out


def test_main_json(capsys):
    assert main(["--json", "100", "c", "f"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == {"value": 100.0, "from": "c", "to": "f", "result": 212.0}


def test_main_file(tmp_path, capsys):
    path = tmp_path / "conversions.txt"
    path.write_text("# comment\n\n1 km m\n100 c f\n", encoding="utf-8")
    assert main(["--file", str(path)]) == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert out == ["1 km = 1000.0000 m", "100 c = 212.0000 f"]


def test_main_stdin(monkeypatch, capsys):
    import io
    monkeypatch.setattr("sys.stdin", io.StringIO("2 kg lb\n"))
    assert main([]) == 0
    assert capsys.readouterr().out.strip() == "2 kg = 4.4092 lb"


def test_main_bad_line_reports_error_but_continues(monkeypatch, capsys):
    import io
    monkeypatch.setattr("sys.stdin", io.StringIO("5 km mi\n5 km kg\n"))
    assert main([]) == 1
    captured = capsys.readouterr()
    assert "5 km = 3.1069 mi" in captured.out
    assert "cannot convert" in captured.err


def test_main_empty_input_is_an_error(monkeypatch, capsys):
    import io
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert main([]) == 1
    assert "no conversions given" in capsys.readouterr().err


def test_main_missing_file_is_an_error(capsys):
    assert main(["--file", "/nonexistent/conversions.txt"]) == 1
    assert "cannot read file" in capsys.readouterr().err
