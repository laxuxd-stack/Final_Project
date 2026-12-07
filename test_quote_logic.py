import pytest
from quote_logic import (
    parse_price,
    load_packages,
    calculate_subtotal,
    calculate_combo_discount,
    convert_currency,
)

def test_parse_price():
    """Verify that parse_price converts strings and empty cells correctly."""
    # Test normal numeric strings.
    assert parse_price("4.99") == 4.99
    assert parse_price("  3.50  ") == 3.5

    # Test empty strings and whitespace.
    assert parse_price("") is None
    assert parse_price("   ") is None


def test_load_packages():
    """Verify that load_packages reads packages.csv correctly."""
    # Load all packages from the CSV file.
    packages = load_packages("packages.csv")

    # Verify total number of services loaded.
    assert len(packages) == 27

    # Verify a service with all four price tiers (S01).
    assert packages["S01"]["name"] == "Netflix Original"
    assert packages["S01"]["standard_bcv"] == 4.99
    assert packages["S01"]["standard_crypto"] == 3.69
    assert packages["S01"]["reseller_bcv"] == 3.40
    assert packages["S01"]["reseller_crypto"] == 3.10

    # Verify a service with missing tiers returns None (S24 - JellyFin).
    assert packages["S24"]["standard_bcv"] == 3.87
    assert packages["S24"]["standard_crypto"] is None
    assert packages["S24"]["reseller_bcv"] is None
    assert packages["S24"]["reseller_crypto"] is None

def test_calculate_subtotal():
    """Verify that calculate_subtotal computes totals and catches invalid tiers."""
    packages = load_packages("packages.csv")

    # Test standard_bcv: 2x Netflix Original (4.99) + 1x Disney+ Standard (1.99).
    order_bcv = {"S01": 2, "S03": 1}
    assert calculate_subtotal(packages, order_bcv, "standard_bcv") == 11.97

    # Test reseller_crypto: 1x Netflix Original (3.10) + 2x HBO Max (0.80).
    order_reseller = {"S01": 1, "S05": 2}
    assert calculate_subtotal(packages, order_reseller, "reseller_crypto") == 4.70

    # Test that zero quantities are ignored.
    order_with_zero = {"S01": 1, "S03": 0}
    assert calculate_subtotal(packages, order_with_zero, "standard_bcv") == 4.99

    # Test that a missing price tier (JellyFin in crypto) raises ValueError.
    with pytest.raises(ValueError):
        calculate_subtotal(packages, {"S24": 1}, "standard_crypto")



def test_calculate_combo_discount():
    """Verify combo discounts apply only to standard_bcv with 2 or more items."""
    # Single item receives no discount.
    assert calculate_combo_discount({"S01": 1}, "standard_bcv") == 0.0

    # Two screens of the same service count as 2 items (-$0.50).
    assert calculate_combo_discount({"S01": 2}, "standard_bcv") == 0.50

    # Four total items receive 3 discounts (-$1.50).
    four_items = {"S01": 2, "S03": 1, "S05": 1}
    assert calculate_combo_discount(four_items, "standard_bcv") == 1.50

    # Crypto and reseller tiers NEVER receive combo discounts.
    assert calculate_combo_discount(four_items, "standard_crypto") == 0.0
    assert calculate_combo_discount(four_items, "reseller_bcv") == 0.0
    assert calculate_combo_discount(four_items, "reseller_crypto") == 0.0


def test_convert_currency():
    """Verify currency conversion from USD to Bs rounds to 2 decimals."""
    assert convert_currency(10.97, 50.0) == 548.50
    assert convert_currency(4.99, 52.35) == 261.23
    assert convert_currency(0.0, 50.0) == 0.0

    
# Call the main function that is part of pytest so that the
# computer will execute the test functions in this file.
pytest.main(["-v", "--tb=line", "-rN", __file__])