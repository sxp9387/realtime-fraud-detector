from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from fraud_detector.transaction import Transaction


@pytest.fixture
def purchase():
    return Transaction(
        id="txn-1",
        card_id="card-1",
        amount=Decimal("42.50"),
        time=datetime(2026, 12, 31, 18, 30, tzinfo=UTC),
        merchant_category="grocery",
        country="US",
        latitude=32.7357,
        longitude=-97.1081,
        device="phone-1",
    )


@pytest.mark.parametrize("amount", ["0.01", "5", "1999.99"])
def test_accepts_valid_amounts(purchase, amount):
    assert replace(purchase, amount=Decimal(amount)).amount == Decimal(amount)


@pytest.mark.parametrize(
    "amount",
    [Decimal("0"), Decimal("-5"), Decimal("1.999"), Decimal("NaN"), Decimal("Infinity"), 42.5],
)
def test_rejects_bad_amounts(purchase, amount):
    with pytest.raises(ValueError, match="amount"):
        replace(purchase, amount=amount)


def test_rejects_time_without_timezone(purchase):
    with pytest.raises(ValueError, match="timezone"):
        replace(purchase, time=datetime(2026, 12, 31, 18, 30))


@pytest.mark.parametrize("field", ["id", "card_id", "merchant_category", "device"])
def test_rejects_blank_text(purchase, field):
    with pytest.raises(ValueError, match=field):
        replace(purchase, **{field: "  "})


@pytest.mark.parametrize("country", ["", "us", "USA", "U1"])
def test_rejects_bad_country_codes(purchase, country):
    with pytest.raises(ValueError, match="country"):
        replace(purchase, country=country)


def test_accepts_coordinates_at_the_limits(purchase):
    corner = replace(purchase, latitude=-90, longitude=180)
    assert (corner.latitude, corner.longitude) == (-90, 180)


@pytest.mark.parametrize(
    ("field", "degrees"),
    [("latitude", 90.1), ("longitude", -180.1), ("latitude", float("nan")), ("longitude", "97")],
)
def test_rejects_bad_coordinates(purchase, field, degrees):
    with pytest.raises(ValueError, match=field):
        replace(purchase, **{field: degrees})
