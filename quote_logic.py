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