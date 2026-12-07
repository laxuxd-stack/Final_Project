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

            


    