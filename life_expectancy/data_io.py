"""Load and save life expectancy data."""

from pathlib import Path

import pandas as pd

from life_expectancy.region import Region

DATA_DIR = Path(__file__).parent / "data"
INPUT_FILE = DATA_DIR / "eu_life_expectancy_raw.tsv"


def load_data(input_file: Path = INPUT_FILE) -> pd.DataFrame:
    """Load life expectancy data from a supported input file."""
    file_format = input_file.suffix.lower()
    if file_format == ".tsv":
        return pd.read_csv(input_file, sep="\t")
    if file_format == ".json":
        return pd.read_json(input_file)
    raise ValueError(f"Unsupported input file format: {input_file.suffix}")


def save_data(life_data_country: pd.DataFrame, country: Region = Region.PT) -> None:
    """Save the cleaned life expectancy data to a CSV file."""
    output_file = DATA_DIR / f"{country.value.lower()}_life_expectancy.csv"
    life_data_country.to_csv(output_file, index=False)
