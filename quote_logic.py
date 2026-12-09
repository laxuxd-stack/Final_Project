import csv
import os
from datetime import datetime


def parse_price(value):
    """Convert a price text from CSV to float or None."""
    cleaned = value.strip()
    if cleaned == "":
        return None
    return float(cleaned)


def load_packages(filename):
    """Read packages.csv and return a dictionary of services."""
    packages = {}

    with open(filename, mode="rt", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        for row in reader:
            package_id = row["id"]
            packages[package_id] = {
                "name": row["name"],
                "standard_bcv": parse_price(row["standard_bcv"]),
                "standard_crypto": parse_price(row["standard_crypto"]),
                "reseller_bcv": parse_price(row["reseller_bcv"]),
                "reseller_crypto": parse_price(row["reseller_crypto"]),
            }

    return packages


def calculate_subtotal(packages_dict, selected_quantities, price_tier):
    """Calculate the subtotal in USD before discounts."""
    subtotal = 0.0

    for package_id, quantity in selected_quantities.items():
        if quantity <= 0:
            continue

        unit_price = packages_dict[package_id][price_tier]
        if unit_price is None:
            raise ValueError(f"Package {package_id} is not available for {price_tier}.")

        subtotal += unit_price * quantity

    return round(subtotal, 2)


def calculate_combo_discount(selected_quantities, price_tier):
    """Calculate $0.50 off per extra item in standard_bcv tier."""
    # Discount only applies to standard_bcv.
    if price_tier != "standard_bcv":
        return 0.0

    total_items = 0
    for quantity in selected_quantities.values():
        if quantity > 0:
            total_items += quantity

    if total_items < 2:
        return 0.0

    discount = (total_items - 1) * 0.5
    return round(discount, 2)


def convert_currency(amount_usd, exchange_rate):
    """Convert USD amount to Bs."""
    return round(amount_usd * exchange_rate, 2)


def normalize_phone(phone_text):
    """Keep only digits and add '+' at the start."""
    digits = ""
    for char in phone_text:
        if char.isdigit():
            digits += char

    if digits == "":
        return ""

    return "+" + digits


def advance_payment_month(date_str):
    """Add 1 month to a DD/MM date."""
    parts = date_str.strip().split("/")
    day = int(parts[0])
    month = int(parts[1])

    if month == 12:
        next_month = 1
    else:
        next_month = month + 1

    return f"{day:02d}/{next_month:02d}"


def rewind_payment_month(date_str):
    """Subtract 1 month from a DD/MM date."""
    parts = date_str.strip().split("/")
    day = int(parts[0])
    month = int(parts[1])

    if month == 1:
        prev_month = 12
    else:
        prev_month = month - 1

    return f"{day:02d}/{prev_month:02d}"


def is_date_token(word):
    """Check if a word is a DD/MM or DD/MM/YYYY date."""
    parts = word.split("/")
    if len(parts) < 2 or len(parts) > 3:
        return False

    for part in parts:
        if not part.isdigit():
            return False

    day = int(parts[0])
    month = int(parts[1])

    if 1 <= day <= 31 and 1 <= month <= 12:
        return True
    return False


def parse_client_cell(cell_text):
    """Get name, phone, and payment date from one text cell."""
    text = cell_text.strip()
    if "+" not in text:
        return None

    words = text.split()
    payment_date = None
    phone_parts = []
    name_parts = []
    reading_phone = False

    for word in words:
        # Check if word is a date.
        if "/" in word and is_date_token(word):
            parts = word.split("/")
            day = int(parts[0])
            month = int(parts[1])
            payment_date = f"{day:02d}/{month:02d}"
            reading_phone = False
            continue

        # Start reading phone number.
        if word.startswith("+") and len(word) > 1 and word[1].isdigit():
            reading_phone = True
            phone_parts.append(word)
            continue

        # Keep reading phone digits.
        if reading_phone:
            cleaned_word = word.replace("-", "").replace("(", "").replace(")", "")
            if cleaned_word.isdigit():
                phone_parts.append(word)
                continue
            else:
                reading_phone = False

        name_parts.append(word)

    raw_phone = " ".join(phone_parts)
    clean_phone = normalize_phone(raw_phone)

    if len(clean_phone) < 9:
        return None

    return {
        "name": " ".join(name_parts),
        "phone": clean_phone,
        "payment_date": payment_date,
    }


def save_quote_to_csv(
    filename,
    client_name,
    price_tier,
    subtotal,
    discount,
    total_usd,
    total_bs,
    items_summary,
):
    """Save one quote to a CSV file."""
    file_exists = os.path.exists(filename)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    with open(filename, mode="at", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)

        if not file_exists:
            writer.writerow([
                "date", "client", "tier", "subtotal_usd",
                "discount_usd", "total_usd", "total_bs", "items"
            ])

        writer.writerow([
            timestamp,
            client_name,
            price_tier,
            f"{subtotal:.2f}",
            f"{discount:.2f}",
            f"{total_usd:.2f}",
            f"{total_bs:.2f}",
            items_summary,
        ])


def format_quote_message(
    packages_dict,
    selected_quantities,
    price_tier,
    subtotal,
    discount,
    total_usd,
    total_bs,
    exchange_rate,
):
    """Build a quote message with payment details."""
    lines = [
        "¡Hola! Aquí tienes el resumen de tu pedido en ZAPPINGNET:",
        "",
    ]

    for pkg_id, qty in selected_quantities.items():
        if qty <= 0:
            continue
        name = packages_dict[pkg_id]["name"]
        unit_price = packages_dict[pkg_id][price_tier]
        line_total = unit_price * qty
        lines.append(f"- {qty}x {name} (${line_total:.2f})")

    lines.append("")

    if discount > 0:
        lines.append(f"Subtotal: ${subtotal:.2f}")
        lines.append(f"Descuento Combo: -${discount:.2f}")

    if "bcv" in price_tier:
        lines.append(
            f"Pago en Bs (Tasa {exchange_rate:.2f} - ${total_usd:.2f}): Bs.S {total_bs:.2f}"
        )
    else:
        lines.append(f"Total a pagar (Divisas / Cripto): ${total_usd:.2f}")

    lines.append("")
    lines.append("¿Deseas confirmar este pedido?")
    lines.append("")
    lines.append("Métodos de Pago - ZAPPINGNET")
    lines.append("----------------------------")

    if "bcv" in price_tier:
        lines.append("Pago Móvil (Mercantil)")
        lines.append("Tel: 0412-0000000")
        lines.append("CI: 00.000.000")
        lines.append('SOLO PONER "PAGO" EN EL CONCEPTO')
    else:
        lines.append("Binance USDT: pagos@ejemplo.com")
        lines.append("Zinli: pagos@ejemplo.com")
        lines.append("Zelle: Pregunte para recibir datos.")
        lines.append("Mercantil Panamá: Cuenta 000000000 | CI: 00.000.000")
        lines.append('SOLO PONER "PAGO" EN EL CONCEPTO')

    return "\n".join(lines)


def find_client_subscriptions(filename, query_text):
    """Find client rows matching a name or phone in a CSV file."""
    matches = []
    search_text = query_text.strip().lower()
    search_phone = normalize_phone(query_text)

    if search_text == "":
        return matches

    with open(filename, mode="rt", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        row_index = 0
        for row in reader:
            info = parse_client_cell(row["client_cell"])
            if info is not None:
                name_match = search_text in info["name"].lower()
                phone_match = len(search_phone) >= 5 and search_phone in info["phone"]

                if name_match or phone_match:
                    matches.append({
                        "row_index": row_index,
                        "service": row["service"],
                        "account_email": row["account_email"],
                        "name": info["name"],
                        "phone": info["phone"],
                        "payment_date": info["payment_date"],
                    })
            row_index += 1

    return matches


def update_client_row_month(filename, row_index, month_change):
    """Add or subtract 1 month for one row in a CSV file."""
    rows = []
    with open(filename, mode="rt", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = reader.fieldnames
        for row in reader:
            rows.append(row)

    if row_index < 0 or row_index >= len(rows):
        return None

    info = parse_client_cell(rows[row_index]["client_cell"])
    if info is None or info["payment_date"] is None:
        return None

    if month_change > 0:
        new_date = advance_payment_month(info["payment_date"])
    else:
        new_date = rewind_payment_month(info["payment_date"])

    rows[row_index]["client_cell"] = f"{info['name']} {info['phone']} {new_date}"

    with open(filename, mode="wt", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return new_date