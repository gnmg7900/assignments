"""Tests for the Region enum."""

from life_expectancy.region import Region


def test_actual_countries():
    """Only countries are returned, not groups of countries."""
    countries = Region.actual_countries()

    assert Region.PT in countries
    assert Region.FR in countries
    assert Region.EU28 not in countries
    assert Region.EFTA not in countries
    assert Region.EA19 not in countries
    assert Region.DE_TOT not in countries
    assert Region.FX not in countries
