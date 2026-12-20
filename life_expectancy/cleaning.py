"""Clean life expectancy data from different input formats."""

from abc import ABC, abstractmethod

import pandas as pd

from life_expectancy.region import Region

COMBINED_COLUMN = "unit,sex,age,geo\\time"
JSON_COLUMNS = {"unit", "sex", "age", "country", "year", "life_expectancy"}
OUTPUT_COLUMNS = ["unit", "sex", "age", "region", "year", "value"]


class CleaningStrategy(ABC):
    """Convert an input format to the pipeline's common tabular representation."""

    @abstractmethod
    def supports(self, life_data: pd.DataFrame) -> bool:
        """Return whether this strategy can process the input data."""

    @abstractmethod
    def clean(self, life_data: pd.DataFrame) -> pd.DataFrame:
        """Return normalized, long-form life expectancy data."""


class TSVCleaningStrategy(CleaningStrategy):
    """Normalize Eurostat's wide TSV format."""

    def supports(self, life_data: pd.DataFrame) -> bool:
        return COMBINED_COLUMN in life_data.columns

    def clean(self, life_data: pd.DataFrame) -> pd.DataFrame:
        life_data_long = pd.melt(
            life_data, id_vars=[COMBINED_COLUMN], var_name="year"
        )
        life_data_long[["unit", "sex", "age", "region"]] = life_data_long[
            COMBINED_COLUMN
        ].str.split(",", expand=True)
        life_data_long = life_data_long.drop(columns=[COMBINED_COLUMN])
        life_data_long = life_data_long[OUTPUT_COLUMNS].copy()

        life_data_long["year"] = life_data_long["year"].str.strip().astype(int)
        life_data_long["value"] = pd.to_numeric(
            life_data_long["value"].str.extract(r"(\d+\.?\d*)")[0],
            errors="coerce",
        )
        return life_data_long.dropna(subset=["value"])


class JSONCleaningStrategy(CleaningStrategy):
    """Normalize Eurostat's record-oriented JSON format."""

    def supports(self, life_data: pd.DataFrame) -> bool:
        return JSON_COLUMNS.issubset(life_data.columns)

    def clean(self, life_data: pd.DataFrame) -> pd.DataFrame:
        life_data_long = life_data[
            ["unit", "sex", "age", "country", "year", "life_expectancy"]
        ].rename(
            columns={"country": "region", "life_expectancy": "value"}
        )
        life_data_long = life_data_long[OUTPUT_COLUMNS].copy()
        life_data_long["year"] = life_data_long["year"].astype(int)
        life_data_long["value"] = pd.to_numeric(
            life_data_long["value"], errors="coerce"
        )
        return life_data_long.dropna(subset=["value"])


def _strategy_for_data(life_data: pd.DataFrame) -> CleaningStrategy:
    strategies = (TSVCleaningStrategy(), JSONCleaningStrategy())
    for strategy in strategies:
        if strategy.supports(life_data):
            return strategy
    raise ValueError(
        f"Unsupported input data columns: {list(life_data.columns)}"
    )


def clean_data(life_data: pd.DataFrame, country: Region = Region.PT) -> pd.DataFrame:
    """Normalize and filter life expectancy data for a specific region."""
    normalized_data = _strategy_for_data(life_data).clean(life_data)
    return normalized_data[normalized_data["region"] == country.value]
