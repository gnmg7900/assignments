"""Tests for the cleaning module"""
import sys
from unittest.mock import Mock

import pandas as pd
import pytest

from life_expectancy import cli, data_io
from life_expectancy.cleaning import clean_data
from life_expectancy.region import Region
from . import FIXTURES_DIR


def test_clean_data(eu_life_expectancy_raw, eu_life_expectancy_expected):
    """Clean the sample data and compare it with the expected output."""
    result = clean_data(eu_life_expectancy_raw, Region.PT)
    pd.testing.assert_frame_equal(
        result.reset_index(drop=True), eu_life_expectancy_expected
    )


def test_clean_data_rejects_unsupported_columns():
    """Reject data that doesn't match a supported input format."""
    with pytest.raises(ValueError, match="Unsupported input data columns"):
        clean_data(pd.DataFrame({"unexpected": []}))


def test_main(
    monkeypatch, tmp_path, eu_life_expectancy_raw, eu_life_expectancy_expected
):
    """Run the pipeline on sample data and check its result and save call."""
    monkeypatch.setattr(sys, "argv", ["life_expectancy.cli"])
    monkeypatch.setattr(cli, "load_data", lambda _input_file: eu_life_expectancy_raw)
    monkeypatch.setattr(data_io, "DATA_DIR", tmp_path)
    to_csv = Mock(side_effect=lambda *args, **kwargs: print("to_csv mocked: no file written"))
    monkeypatch.setattr(pd.DataFrame, "to_csv", to_csv)

    result = cli.main()

    pd.testing.assert_frame_equal(
        result.reset_index(drop=True), eu_life_expectancy_expected
    )
    to_csv.assert_called_once_with(
        tmp_path / "pt_life_expectancy.csv", index=False
    )


def test_main_json_end_to_end(monkeypatch, tmp_path):
    """Run the full pipeline using the JSON input format."""
    input_file = FIXTURES_DIR / "life_expectancy_sample.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["life_expectancy.cli", "--input-file", str(input_file)],
    )
    monkeypatch.setattr(data_io, "DATA_DIR", tmp_path)

    result = cli.main()
    expected = pd.DataFrame(
        {
            "unit": ["YR", "YR"],
            "sex": ["F", "F"],
            "age": ["Y65", "Y65"],
            "region": ["PT", "PT"],
            "year": [2021, 2020],
            "value": [21.2, 20.7],
        }
    )

    pd.testing.assert_frame_equal(result.reset_index(drop=True), expected)
    saved_data = pd.read_csv(tmp_path / "pt_life_expectancy.csv")
    pd.testing.assert_frame_equal(saved_data, expected)


def test_main_invalid_region(monkeypatch):
    """Reject a region that is not part of the Region enum."""
    monkeypatch.setattr(sys, "argv", ["life_expectancy.cli", "--country", "XX"])

    with pytest.raises(SystemExit):
        cli.main()
