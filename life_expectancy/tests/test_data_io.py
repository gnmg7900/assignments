"""Tests for life expectancy data input and output."""

from unittest.mock import Mock

import pandas as pd
import pytest

from life_expectancy import data_io
from life_expectancy.region import Region


def test_load_data(monkeypatch):
    """Load the TSV file using pandas."""
    expected = pd.DataFrame({"region": ["PT"]})
    read_csv = Mock(return_value=expected)
    monkeypatch.setattr(data_io.pd, "read_csv", read_csv)

    result = data_io.load_data()

    assert result is expected
    read_csv.assert_called_once_with(data_io.INPUT_FILE, sep="\t")


def test_load_json_data(monkeypatch, tmp_path):
    """Load a JSON file using pandas."""
    input_file = tmp_path / "life_expectancy.json"
    expected = pd.DataFrame({"country": ["PT"]})
    read_json = Mock(return_value=expected)
    monkeypatch.setattr(data_io.pd, "read_json", read_json)

    result = data_io.load_data(input_file)

    assert result is expected
    read_json.assert_called_once_with(input_file)


def test_load_data_rejects_unsupported_format(tmp_path):
    """Reject input files with an unsupported extension."""
    input_file = tmp_path / "life_expectancy.csv"

    with pytest.raises(ValueError, match="Unsupported input file format"):
        data_io.load_data(input_file)


def test_save_data(monkeypatch, tmp_path):
    """Save data without writing a file during the test."""
    monkeypatch.setattr(data_io, "DATA_DIR", tmp_path)
    to_csv = Mock(side_effect=lambda *args, **kwargs: print("to_csv mocked: no file written"))
    monkeypatch.setattr(pd.DataFrame, "to_csv", to_csv)
    data = pd.DataFrame({"region": ["PT"]})

    data_io.save_data(data, Region.PT)

    to_csv.assert_called_once_with(
        tmp_path / "pt_life_expectancy.csv", index=False
    )
