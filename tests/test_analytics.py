
import pandas as pd
import pytest

from analytics.price_analysis.price_analyzer import (
    analyze_regional_prices,
    calculate_price_spread,
    identify_price_opportunities,
)

from analytics.arbitrage_engine.arbitrage_detector import (
    detect_arbitrage_opportunities,
)

from analytics.spoilage_analysis.spoilage_analyzer import (
    calculate_spoilage_risk,
)


@pytest.fixture
def price_data():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-01",
            "2026-01-01",
            "2026-01-01",
        ]),
        "region": ["North", "South", "East", "West"],
        "type": [
            "conventional",
            "conventional",
            "organic",
            "organic",
        ],
        "average_price": [2.0, 4.0, 3.0, 5.0],
    })


@pytest.fixture
def weather_data():
    return pd.DataFrame({
        "location": ["A", "B", "C"],
        "temperature_c": [20, 26, 30],
        "humidity_percent": [50, 85, 90],
        "precipitation_mm": [0, 6, 10],
        "wind_speed_kmh": [10, 35, 40],
    })


# ---------------- PRICE ANALYSIS TESTS ----------------

def test_analyze_regional_prices(price_data):
    result = analyze_regional_prices(price_data)

    assert len(result) == 4
    assert "mean" in result.columns
    assert "median" in result.columns
    assert "min" in result.columns
    assert "max" in result.columns
    assert "count" in result.columns


def test_calculate_price_spread(price_data):
    result = calculate_price_spread(price_data)

    conventional = result[
        result["type"] == "conventional"
    ].iloc[0]

    assert conventional["lowest_price"] == 2.0
    assert conventional["highest_price"] == 4.0
    assert conventional["price_spread"] == 2.0
    assert conventional["regions_available"] == 2


def test_identify_price_opportunities(price_data):
    result = identify_price_opportunities(price_data)

    assert len(result) == 2

    conventional = result[
        result["type"] == "conventional"
    ].iloc[0]

    assert conventional["lowest_region"] == "North"
    assert conventional["highest_region"] == "South"
    assert conventional["price_difference"] == 2.0


def test_single_region_has_no_price_opportunity():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]),
        "region": ["North"],
        "type": ["conventional"],
        "average_price": [2.0],
    })

    result = identify_price_opportunities(df)

    assert result.empty


# ---------------- ARBITRAGE TESTS ----------------

def test_detect_arbitrage_opportunities(price_data):
    result = detect_arbitrage_opportunities(price_data)

    assert len(result) == 2

    conventional = result[
        result["type"] == "conventional"
    ].iloc[0]

    assert conventional["source_region"] == "North"
    assert conventional["destination_region"] == "South"
    assert conventional["gross_spread"] == 2.0
    assert conventional["estimated_cost"] == 0.28
    assert conventional["estimated_net_margin"] == 1.72
    assert conventional["opportunity"] == "Potential Opportunity"


def test_arbitrage_without_profitable_spread():
    df = pd.DataFrame({
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-01",
        ]),
        "region": ["North", "South"],
        "type": ["conventional", "conventional"],
        "average_price": [2.0, 2.1],
    })

    result = detect_arbitrage_opportunities(df)

    assert len(result) == 1
    assert result.iloc[0]["estimated_net_margin"] < 0
    assert (
        result.iloc[0]["opportunity"]
        == "Not Profitable Under Assumptions"
    )


def test_arbitrage_single_region_returns_empty():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2026-01-01"]),
        "region": ["North"],
        "type": ["conventional"],
        "average_price": [2.0],
    })

    result = detect_arbitrage_opportunities(df)

    assert result.empty


# ---------------- SPOILAGE ANALYSIS TESTS ----------------

def test_calculate_spoilage_risk_scores(weather_data):
    result = calculate_spoilage_risk(weather_data)

    assert result["spoilage_risk_score"].tolist() == [
        0, 100, 100
    ]


def test_calculate_spoilage_risk_levels(weather_data):
    result = calculate_spoilage_risk(weather_data)

    assert result["risk_level"].astype(str).tolist() == [
        "Low", "High", "High"
    ]


def test_spoilage_risk_does_not_modify_original(weather_data):
    original = weather_data.copy()

    calculate_spoilage_risk(weather_data)

    pd.testing.assert_frame_equal(weather_data, original)


def test_arbitrage_zero_net_margin_is_not_profitable():
    df = pd.DataFrame({
        "date": pd.to_datetime([
            "2026-01-01",
            "2026-01-01",
        ]),
        "region": ["North", "South"],
        "type": ["conventional", "conventional"],
        "average_price": [2.00, 2.28],
    })

    result = detect_arbitrage_opportunities(df)

    assert len(result) == 1
    assert result.iloc[0]["gross_spread"] == 0.28
    assert result.iloc[0]["estimated_net_margin"] == 0.0
    assert (
        result.iloc[0]["opportunity"]
        == "Not Profitable Under Assumptions"
    )

# ---------------- ARBITRAGE INPUT VALIDATION TESTS ----------------

def test_arbitrage_rejects_non_dataframe_input():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        detect_arbitrage_opportunities([1, 2, 3])


def test_arbitrage_rejects_missing_columns():
    df = pd.DataFrame({
        "date": ["2026-01-01"],
        "region": ["North"],
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        detect_arbitrage_opportunities(df)


def test_arbitrage_rejects_missing_values():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-01"],
        "region": ["North", "South"],
        "type": ["conventional", "conventional"],
        "average_price": [2.0, None],
    })

    with pytest.raises(ValueError, match="missing values"):
        detect_arbitrage_opportunities(df)


def test_arbitrage_rejects_non_numeric_prices():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-01"],
        "region": ["North", "South"],
        "type": ["conventional", "conventional"],
        "average_price": ["invalid", "2.5"],
    })

    with pytest.raises(TypeError, match="numeric values"):
        detect_arbitrage_opportunities(df)


def test_arbitrage_rejects_negative_prices():
    df = pd.DataFrame({
        "date": ["2026-01-01", "2026-01-01"],
        "region": ["North", "South"],
        "type": ["conventional", "conventional"],
        "average_price": [-2.0, 2.5],
    })

    with pytest.raises(ValueError, match="negative values"):
        detect_arbitrage_opportunities(df)