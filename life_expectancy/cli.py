"""Command-line entry point for cleaning life expectancy data"""

import argparse
from pathlib import Path

import pandas as pd

from life_expectancy.cleaning import clean_data
from life_expectancy.data_io import INPUT_FILE, load_data, save_data
from life_expectancy.region import Region


def main() -> pd.DataFrame:
    """Parse command-line options and run the cleaning process"""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input-file",
        type=Path,
        default=INPUT_FILE,
        help="Input TSV or JSON file",
    )
    parser.add_argument(
        "--country",
        type=Region,
        default=Region.PT,
        help="Region code to filter the life expectancy data (e.g. PT)",
    )
    args = parser.parse_args()

    life_data = load_data(args.input_file)
    cleaned_data = clean_data(life_data, country=args.country)
    save_data(cleaned_data, country=args.country)
    return cleaned_data


if __name__ == "__main__":  # pragma: no cover
    main()
