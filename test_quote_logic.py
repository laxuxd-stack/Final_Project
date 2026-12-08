import pytest
from quote_logic import (
    parse_price,
    load_packages,
    calculate_subtotal,
    calculate_combo_discount,
    convert_currency,
    normalize_phone,
    advance_payment_month,
    is_date_token,
    parse_client_cell,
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


def test_normalize_phone():
    """Verify that international phone numbers are cleaned and standardized."""
    assert normalize_phone("+58 412-5551234") == "+584125551234"
    assert normalize_phone("+1 (984) 296-5832") == "+19842965832"
    assert normalize_phone("+34 612 345 678") == "+34612345678"
    assert normalize_phone("   ") == ""
    assert normalize_phone("") == ""


def test_advance_payment_month():
    """Verify that payment dates advance one month while keeping the original day."""
    # Keep impossible day 31 when advancing into February and March.
    assert advance_payment_month("31/01") == "31/02"
    assert advance_payment_month("31/02") == "31/03"

    # Wrap December to January and pad single-digit values with zeros.
    assert advance_payment_month("15/12") == "15/01"
    assert advance_payment_month("5/9") == "05/10"

def test_is_date_token():
    """Verify that is_date_token identifies valid DD/MM and DD/MM/YYYY strings."""
    # Valid formats (including impossible calendar days like 31/02).
    assert is_date_token("27/11") is True
    assert is_date_token("31/02") is True
    assert is_date_token("5/9/2026") is True

    # Invalid formats.
    assert is_date_token("32/01") is False
    assert is_date_token("15/13") is False
    assert is_date_token("N/A") is False
    assert is_date_token("2026") is False


def test_parse_client_cell():
    """Verify that parse_client_cell extracts name, phone, and payment date."""
    # Phone before date (+58 format).
    client_1 = parse_client_cell("Cliente Sofía Guzmán +58 412-5551234 27/11")
    assert client_1 == {
        "name": "Cliente Sofía Guzmán",
        "phone": "+584125551234",
        "payment_date": "27/11",
    }

    # Date before phone with parentheses (+1 format).
    client_2 = parse_client_cell("Alirio ramirez 24/11 +1 (984) 296-5832")
    assert client_2 == {
        "name": "Alirio ramirez",
        "phone": "+19842965832",
        "payment_date": "24/11",
    }

    # Phone with spaces and single-digit date (+34 format).
    client_3 = parse_client_cell("Juan Perez +34 612 345 678 5/2")
    assert client_3 == {
        "name": "Juan Perez",
        "phone": "+34612345678",
        "payment_date": "05/02",
    }

    # Non-client cells and too-short numbers must return None.
    assert parse_client_cell("Clave: 224411") is None
    assert parse_client_cell("Disney+ Standard") is None
    assert parse_client_cell("Test +58 123") is None

    
# Call the main function that is part of pytest so that the
# computer will execute the test functions in this file.
pytest.main(["-v", "--tb=line", "-rN", __file__])