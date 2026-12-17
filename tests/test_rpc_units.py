from decimal import Decimal

import pytest

from bitcoin_block_etl.rpc import value_to_sats


@pytest.mark.parametrize(
    ("value", "expected_sats"),
    [
        ("50.00000000", 5_000_000_000),
        ("0.00001410", 1_410),
        ("0", 0),
        ("1.000000000", 100_000_000),
        ("-0.5", -50_000_000),
    ],
)
def test_value_to_sats(value: str, expected_sats: int) -> None:
    assert value_to_sats(Decimal(value)) == expected_sats


def test_value_to_sats_rejects_fraction_of_satoshi() -> None:
    with pytest.raises(ValueError):
        value_to_sats(Decimal("0.000000001"))
