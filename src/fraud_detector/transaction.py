import json
import math
from dataclasses import asdict, dataclass, fields
from datetime import datetime
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Transaction:
    """A single card purchase. Raises ValueError if any field is invalid."""

    id: str
    card_id: str
    amount: Decimal
    time: datetime
    merchant_category: str
    country: str
    latitude: float
    longitude: float
    device: str

    def __post_init__(self):
        for name in ("id", "card_id", "merchant_category", "device"):
            text = getattr(self, name)
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"{name} must be a non-empty string")

        _check_amount(self.amount)

        if not isinstance(self.time, datetime) or self.time.utcoffset() is None:
            raise ValueError("time must be a datetime with a timezone")

        if not _is_country_code(self.country):
            raise ValueError("country must be a two-letter uppercase code")

        _check_coordinate("latitude", self.latitude, 90)
        _check_coordinate("longitude", self.longitude, 180)

    def to_json(self):
        record = asdict(self)
        # As a string, the amount never passes through a float on the way back.
        record["amount"] = str(self.amount)
        record["time"] = self.time.isoformat()
        return json.dumps(record)

    @classmethod
    def from_json(cls, text):
        """Read a transaction from JSON. Raises ValueError if it is malformed or invalid."""
        record = json.loads(text)
        if not isinstance(record, dict):
            raise ValueError("transaction must be a JSON object")

        expected = {field.name for field in fields(cls)}
        if record.keys() != expected:
            wrong = ", ".join(sorted(record.keys() ^ expected))
            raise ValueError(f"missing or unknown fields: {wrong}")

        for name in ("amount", "time"):
            if not isinstance(record[name], str):
                raise ValueError(f"{name} must be a string")
        try:
            record["amount"] = Decimal(record["amount"])
        except InvalidOperation:
            raise ValueError("amount is not a number") from None
        record["time"] = datetime.fromisoformat(record["time"])
        return cls(**record)


def _check_amount(amount):
    # Floats can't hold most cent values exactly, so they are refused, not converted.
    if not isinstance(amount, Decimal):
        raise ValueError("amount must be a Decimal")
    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be greater than zero")
    if amount.as_tuple().exponent < -2:
        raise ValueError("amount can't have more than two decimal places")


def _is_country_code(country):
    return (
        isinstance(country, str)
        and len(country) == 2
        and country.isascii()
        and country.isalpha()
        and country.isupper()
    )


def _check_coordinate(name, degrees, limit):
    if not isinstance(degrees, (int, float)) or not math.isfinite(degrees):
        raise ValueError(f"{name} must be a number")
    if abs(degrees) > limit:
        raise ValueError(f"{name} must be between -{limit} and {limit}")
