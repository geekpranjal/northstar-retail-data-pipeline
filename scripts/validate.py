
import csv
import sys
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation

EXPECTED_COLUMNS = [
    "OrderID",
    "Date",
    "Branch",
    "Product",
    "Quantity",
    "UnitPrice"
]

VALID_BRANCHES = {"North", "South", "East"}


def validate_file(file_path):

    errors = []

    try:
        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:

            reader = csv.DictReader(file)

            # Check exact column header
            if reader.fieldnames != EXPECTED_COLUMNS:
                errors.append("Incorrect CSV header")
                return False, errors

            rows = list(reader)

            if not rows:
                errors.append("CSV file is empty")
                return False, errors

            branches = set()
            dates = set()

            for row_number, row in enumerate(rows, start=2):

                # Check missing values
                if any(
                    value is None or not value.strip()
                    for value in row.values()
                ):
                    errors.append(
                        f"Row {row_number}: Missing mandatory value"
                    )
                    continue

                # Validate date
                try:
                    date_value = datetime.strptime(
                        row["Date"], "%Y-%m-%d"
                    )
                    if date_value.strftime("%Y-%m-%d") != row["Date"]:
                        raise ValueError()
                except ValueError:
                    errors.append(
                        f"Row {row_number}: Invalid ISO date"
                    )

                # Validate quantity
                try:
                    quantity = int(row["Quantity"])

                    if quantity <= 0 or str(quantity) != row["Quantity"]:
                        raise ValueError()

                except ValueError:
                    errors.append(
                        f"Row {row_number}: Invalid Quantity"
                    )

                # Validate unit price
                try:
                    price = Decimal(row["UnitPrice"])

                    if not price.is_finite() or price <= 0:
                        raise ValueError()

                except (InvalidOperation, ValueError):
                    errors.append(
                        f"Row {row_number}: Invalid UnitPrice"
                    )

                # Validate branch
                if row["Branch"] not in VALID_BRANCHES:
                    errors.append(
                        f"Row {row_number}: Invalid Branch"
                    )

                branches.add(row["Branch"])
                dates.add(row["Date"])

            # Check consistency within file
            if len(branches) != 1:
                errors.append("Inconsistent branch within file")

            if len(dates) != 1:
                errors.append("Inconsistent date within file")

    except (OSError, UnicodeError, csv.Error) as error:
        errors.append(f"File reading error: {error}")

    return len(errors) == 0, errors


if __name__ == "__main__":

    data_folder = Path("../data")

    for file_path in sorted(data_folder.glob("*.csv")):

        valid, errors = validate_file(file_path)

        print("\nFile:", file_path.name)

        if valid:
            print("STATUS: VALID")
        else:
            print("STATUS: INVALID")

            for error in errors:
                print("ERROR:", error)
