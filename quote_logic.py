import csv


def parse_price(value):
    """Convert a price string from CSV into a float or None.
    Parameters
        value: a string containing a price or an empty string.
    Return: a float if value has a number, or None if it is empty.
    """

    # Remove extra spaces from the text.
    cleaned = value.strip()

     # Return None if the cell is empty.
    if cleaned == "":
        return None

     # Convert the text to a decimal number.
    
    return float(cleaned)


def load_packages(filename):
    """Read a CSV file of packages and return a compound dictionary.
    Parameters
        filename: the name or path of the CSV file.
    Return: a dictionary mapping each package ID to its details and prices.
    """

    # Create an empty dictionary to store the packages.

    packages = {}

    # Open the CSV file for reading.

    with open(filename, mode="rt", encoding="utf-8") as csv_file:

        # Read rows as dictionaries using the header names.
        reader = csv.DictReader(csv_file)

        # Loop through each row in the CSV file.

        for row in reader:         
            # Extract the package ID from the row.
            package_id = row["id"]

            # Store the package name and parsed prices in the dictionary.
            packages[package_id] = {
                "name": row["name"],
                "standard_bcv": parse_price(row["standard_bcv"]),
                "standard_crypto": parse_price(row["standard_crypto"]),
                "reseller_bcv": parse_price(row["reseller_bcv"]),
                "reseller_crypto": parse_price(row["reseller_crypto"]),
                        
            }

    # Return the completed dictionary of packages.
    return packages

def calculate_subtotal(packages_dict, selected_quantities, price_tier):
    """Calculate the subtotal before discounts for selected packages.
    Parameters
        packages_dict: compound dictionary loaded from packages.csv.
        selected_quantities: dictionary mapping package ID to quantity.
        price_tier: string ('standard_bcv', 'standard_crypto',
            'reseller_bcv', or 'reseller_crypto').
    Return: the subtotal in USD rounded to 2 decimal places.
    """

    # Start the subtotal at zero.
    subtotal = 0.0
    
    # Loop through each selected package ID and its quantity.
    for package_id, quantity in selected_quantities.items():
        if quantity <= 0:
            continue

        # Get the unit price for the selected tier.     

        unit_price = packages_dict[package_id][price_tier]
        if unit_price is None:
            raise ValueError(f"Package {package_id} is not available for {price_tier}.")

        # Add the line total to the subtotal.
        subtotal += unit_price * quantity

    # Return the subtotal rounded to 2 decimal places.
    return round(subtotal, 2)


def calculate_combo_discount(selected_quantities, price_tier):
    """Calculate the combo discount ($0.50 off starting from the 2nd item).
    Discounts apply only to the standard_bcv tier.
    Parameters
        selected_quantities: dictionary mapping package ID to quantity.
        price_tier: string with the selected price tier.
    Return: the discount amount in USD rounded to 2 decimal places.
    """
    # Combo discounts apply only to the standard_bcv tier.
    if price_tier != "standard_bcv":
        return 0.0

    total_items = 0

    for quantity in selected_quantities.values():
        if quantity > 0:
            total_items += quantity

    # No discount applies for fewer than 2 items.

    if total_items < 2:
        return 0.0

    discount = (total_items - 1) * 0.5

    return round(discount, 2)

def convert_currency(amount_usd, exchange_rate):
    """Convert an amount from USD to local currency.
    Parameters
        amount_usd: amount in US dollars.
        exchange_rate: exchange rate (Bs per USD).
    Return: converted amount rounded to 2 decimal places.
    """

    # Multiply the USD amount by the exchange rate and round to 2 decimals.
    return round(amount_usd * exchange_rate, 2)

def normalize_phone(phone_text):
    """Remove non-numeric characters from a phone string and standardize it.
    Parameters
        phone_text: string containing a phone number in any format.
    Return: a standardized phone string with '+' and digits (e.g. '+584125551234'), or '' if empty.
    """

    # Keep only numeric digits from the phone string.
    digits = ""
    for char in phone_text:
        if char.isdigit():
            digits += char

    # Return an empty string if no digits were found.
    if digits == "":
        return ""


    # Add the '+' prefix to standardize any international phone number.
    return "+" + digits


def advance_payment_month(date_str):
    """Advance a DD/MM payment date by one month while keeping the same day.
    Parameters
        date_str: string formatted as 'DD/MM' (for example, '31/01').
    Return: string formatted as 'DD/MM' with the next month.
    """

    # Split the date string into day and month parts.

    parts = date_str.strip().split("/")

    # Convert day and month strings to integers.
    day = int(parts[0])
    month = int(parts[1])

    # Wrap December (12) around to January (1); otherwise add 1.

    if month == 12:
        next_month = 1

    else:
        next_month = month +1

    # Format both day and month with two digits (DD/MM).
    return f"{day:02d}/{next_month:02d}"



def is_date_token(word):
    """Check if a single word is formatted as a date (DD/MM or DD/MM/YYYY).
    Parameters
        word: a string without spaces.
    Return: True if the word is a valid date format, otherwise False.
    """

    parts = word.split("/")
    # Split the word by '/' and check if it has 2 or 3 parts.
    if len(parts) < 2 or len(parts) > 3:
        return False

    # Make sure every part contains only digits.
    for part in parts:
        if not part.isdigit():
            return False

    # Convert day and month to integers and check valid ranges.

    day = int(parts[0])
    month = int(parts[1])

    if 1 <= day <= 31 and 1 <= month <= 12:
        return True
    return False


def parse_client_cell(cell_text):
    """Extract client name, phone, and payment date from a text cell.
    Parameters
        cell_text: string from a spreadsheet cell.
    Return: a dictionary with 'name', 'phone', and 'payment_date', or None
        if the cell does not contain a valid international phone number.
    """
    # Remove extra spaces and skip cells without a '+' sign.
    text = cell_text.strip()
    if "+" not in text:
        return None

    # Split the cell into individual words and prepare storage lists.
    words = text.split()
    payment_date = None
    phone_parts = []
    name_parts = []
    reading_phone = False

    for word in words:
        # Check if the word is a payment date.
        if "/" in word and is_date_token(word):
            parts = word.split("/")
            day = int(parts[0])
            month = int(parts[1])
            payment_date = f"{day:02d}/{month:02d}"
            reading_phone = False
            continue  

        # Start reading a phone number when a word starts with '+' and a digit.
        if word.startswith("+") and len(word) > 1 and word[1].isdigit():
            reading_phone = True
            phone_parts.append(word)
            continue

        # Keep adding numeric chunks while reading a phone number.
        if reading_phone:
            cleaned_word = word.replace("-", "").replace("(", "").replace(")", "")
            if cleaned_word.isdigit():
                phone_parts.append(word)
                continue
            else:
                reading_phone = False

        # Otherwise, treat the word as part of the client's name.

        name_parts.append(word) 

    # Join phone parts and clean them with normalize_phone.
    raw_phone = " ".join(phone_parts)
    clean_phone = normalize_phone(raw_phone)

    # Reject invalid phones with fewer than 8 digits (plus the '+' sign).

    if len(clean_phone) < 9:
        return None

    # Return the extracted client information as a dictionary.

    return {
        "name": " ".join(name_parts),
        "phone": clean_phone,
        "payment_date": payment_date,
        }