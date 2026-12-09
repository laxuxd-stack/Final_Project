import csv
import os
import pytest
from quote_logic import (
    parse_price,
    load_packages,
    calculate_subtotal,
    calculate_combo_discount,
    convert_currency,
    normalize_phone,
    advance_payment_month,
    rewind_payment_month,
    is_date_token,
    parse_client_cell,
    save_quote_to_csv,
    format_quote_message,
    find_client_subscriptions,
    update_client_row_month,
)


def test_parse_price():
    """Test converting price text to float or None."""
    assert parse_price("4.99") == 4.99
    assert parse_price("  3.50  ") == 3.5
    assert parse_price("") is None
    assert parse_price("   ") is None


def test_load_packages():
    """Test loading services from packages.csv."""
    packages = load_packages("packages.csv")
    assert len(packages) == 27

    # Check a service with all four prices.
    assert packages["S01"]["name"] == "Netflix Original"
    assert packages["S01"]["standard_bcv"] == 4.99
    assert packages["S01"]["standard_crypto"] == 3.69
    assert packages["S01"]["reseller_bcv"] == 3.40
    assert packages["S01"]["reseller_crypto"] == 3.10

    # Check a service with empty prices.
    assert packages["S24"]["standard_bcv"] == 3.87
    assert packages["S24"]["standard_crypto"] is None
    assert packages["S24"]["reseller_bcv"] is None
    assert packages["S24"]["reseller_crypto"] is None

    # Second call: verify missing file raises FileNotFoundError.
    with pytest.raises(FileNotFoundError):
        load_packages("missing_packages.csv")


def test_calculate_subtotal():
    """Test subtotal calculation and missing tier error."""
    packages = load_packages("packages.csv")

    assert calculate_subtotal(packages, {"S01": 2, "S03": 1}, "standard_bcv") == 11.97
    assert calculate_subtotal(packages, {"S01": 1, "S05": 2}, "reseller_crypto") == 4.70
    assert calculate_subtotal(packages, {"S01": 1, "S03": 0}, "standard_bcv") == 4.99

    with pytest.raises(ValueError):
        calculate_subtotal(packages, {"S24": 1}, "standard_crypto")


def test_calculate_combo_discount():
    """Test combo discount rules."""
    assert calculate_combo_discount({"S01": 1}, "standard_bcv") == 0.0
    assert calculate_combo_discount({"S01": 2}, "standard_bcv") == 0.50

    four_items = {"S01": 2, "S03": 1, "S05": 1}
    assert calculate_combo_discount(four_items, "standard_bcv") == 1.50
    assert calculate_combo_discount(four_items, "standard_crypto") == 0.0
    assert calculate_combo_discount(four_items, "reseller_bcv") == 0.0
    assert calculate_combo_discount(four_items, "reseller_crypto") == 0.0


def test_convert_currency():
    """Test USD to Bs conversion."""
    assert convert_currency(10.97, 50.0) == 548.50
    assert convert_currency(4.99, 52.35) == 261.23
    assert convert_currency(0.0, 50.0) == 0.0


def test_normalize_phone():
    """Test cleaning phone numbers."""
    assert normalize_phone("+58 412-5551234") == "+584125551234"
    assert normalize_phone("+1 (984) 296-5832") == "+19842965832"
    assert normalize_phone("+34 612 345 678") == "+34612345678"
    assert normalize_phone("   ") == ""
    assert normalize_phone("") == ""


def test_advance_payment_month():
    """Test adding 1 month to payment dates."""
    assert advance_payment_month("31/01") == "31/02"
    assert advance_payment_month("31/02") == "31/03"
    assert advance_payment_month("15/12") == "15/01"
    assert advance_payment_month("5/9") == "05/10"


def test_rewind_payment_month():
    """Test subtracting 1 month from payment dates."""
    assert rewind_payment_month("15/01") == "15/12"
    assert rewind_payment_month("31/03") == "31/02"
    assert rewind_payment_month("5/10") == "05/09"


def test_is_date_token():
    """Test checking valid and invalid date words."""
    assert is_date_token("27/11") is True
    assert is_date_token("31/02") is True
    assert is_date_token("5/9/2026") is True
    assert is_date_token("32/01") is False
    assert is_date_token("15/13") is False
    assert is_date_token("N/A") is False
    assert is_date_token("2026") is False


def test_parse_client_cell():
    """Test reading client name, phone, and date from text."""
    client_1 = parse_client_cell("Cliente Sofía Guzmán +58 412-5551234 27/11")
    assert client_1 == {
        "name": "Cliente Sofía Guzmán",
        "phone": "+584125551234",
        "payment_date": "27/11",
    }

    client_2 = parse_client_cell("Alirio ramirez 24/11 +1 (984) 296-5832")
    assert client_2 == {
        "name": "Alirio ramirez",
        "phone": "+19842965832",
        "payment_date": "24/11",
    }

    client_3 = parse_client_cell("Juan Perez +34 612 345 678 5/2")
    assert client_3 == {
        "name": "Juan Perez",
        "phone": "+34612345678",
        "payment_date": "05/02",
    }

    assert parse_client_cell("Clave: 224411") is None
    assert parse_client_cell("Disney+ Standard") is None
    assert parse_client_cell("Test +58 123") is None


def test_save_quote_to_csv():
    """Test saving quotes to a CSV file."""
    test_file = "test_temp_quotes.csv"
    if os.path.exists(test_file):
        os.remove(test_file)

    # First call: creates file with header and first quote.
    save_quote_to_csv(
        test_file,
        "Sofía Guzmán",
        "standard_bcv",
        11.97,
        1.00,
        10.97,
        548.50,
        "2x Netflix Original, 1x Disney+ Standard",
    )

    # Second call: appends a second quote without duplicating the header.
    save_quote_to_csv(
        test_file,
        "Juan Pérez",
        "standard_crypto",
        3.69,
        0.00,
        3.69,
        184.50,
        "1x Netflix Original",
    )

    with open(test_file, mode="rt", encoding="utf-8") as csv_file:
        lines = csv_file.readlines()

    assert len(lines) == 3
    assert "date,client,tier,subtotal_usd" in lines[0]
    assert "Sofía Guzmán,standard_bcv,11.97,1.00,10.97,548.50" in lines[1]
    assert "Juan Pérez,standard_crypto,3.69,0.00,3.69,184.50" in lines[2]
    os.remove(test_file)


def test_format_quote_message():
    """Test building quote messages for BCV and Crypto."""
    packages = load_packages("packages.csv")

    msg_bcv = format_quote_message(
        packages, {"S01": 2, "S03": 1}, "standard_bcv",
        11.97, 1.00, 10.97, 548.50, 50.00
    )
    assert "ZAPPINGNET" in msg_bcv
    assert "2x Netflix Original" in msg_bcv
    assert "Descuento Combo: -$1.00" in msg_bcv
    assert "Tasa 50.00" in msg_bcv
    assert "Bs.S 548.50" in msg_bcv
    assert "Pago Móvil (Mercantil)" in msg_bcv
    assert "Binance USDT" not in msg_bcv

    msg_crypto = format_quote_message(
        packages, {"S01": 1}, "standard_crypto",
        3.69, 0.0, 3.69, 184.50, 50.00
    )
    assert "1x Netflix Original" in msg_crypto
    assert "Descuento Combo" not in msg_crypto
    assert "$3.69" in msg_crypto
    assert "Binance USDT" in msg_crypto
    assert "Mercantil Panamá" in msg_crypto
    assert "Pago Móvil" not in msg_crypto


def test_find_and_update_client_csv():
    """Test finding client rows and changing only one row date."""
    test_file = "test_temp_clients.csv"
    with open(test_file, mode="wt", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["service", "account_email", "client_cell"])
        writer.writerow(["Netflix Original", "c1@test.com", "Sofía Guzmán +58 412-5551234 27/11"])
        writer.writerow(["Disney+ Standard", "c2@test.com", "Sofía Guzmán +58 412-5551234 10/12"])

    matches = find_client_subscriptions(test_file, "Sofía")
    assert len(matches) == 2
    assert matches[0]["payment_date"] == "27/11"

    # Add 1 month only to row 1.
    assert update_client_row_month(test_file, 1, 1) == "10/01"
    rows_plus = find_client_subscriptions(test_file, "+584125551234")
    assert rows_plus[0]["payment_date"] == "27/11"
    assert rows_plus[1]["payment_date"] == "10/01"

    # Subtract 1 month from row 1 to undo.
    assert update_client_row_month(test_file, 1, -1) == "10/12"
    rows_minus = find_client_subscriptions(test_file, "Sofía")
    assert rows_minus[0]["payment_date"] == "27/11"
    assert rows_minus[1]["payment_date"] == "10/12"

    os.remove(test_file)


pytest.main(["-v", "--tb=line", "-rN", __file__])



