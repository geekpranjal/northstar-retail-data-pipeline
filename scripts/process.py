

import csv
from pathlib import Path
from collections import defaultdict
from decimal import Decimal

OUTPUT_FOLDER = Path.home() / "northstar-retail" / "output"
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


def process_files(valid_files):
    """
    Process only the CSV files that passed validation.
    Generate a branch-wise sales summary.
    """

    summary = defaultdict(lambda: {
        "OrderCount": 0,
        "UnitsSold": 0,
        "TotalRevenue": Decimal("0")
    })

    for file_path in valid_files:
        file_path = Path(file_path)

        print("Processing:", file_path.name)

        with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                branch = row["Branch"]
                quantity = int(row["Quantity"])
                unit_price = Decimal(row["UnitPrice"])

                revenue = quantity * unit_price

                summary[branch]["OrderCount"] += 1
                summary[branch]["UnitsSold"] += quantity
                summary[branch]["TotalRevenue"] += revenue

    output_file = OUTPUT_FOLDER / "branch_summary.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Branch",
            "OrderCount",
            "UnitsSold",
            "TotalRevenue"
        ])

        total_orders = 0
        total_units = 0
        total_revenue = Decimal("0")

        for branch in ["North", "South", "East"]:
            if branch not in summary:
                continue

            values = summary[branch]

            writer.writerow([
                branch,
                values["OrderCount"],
                values["UnitsSold"],
                values["TotalRevenue"]
            ])

            total_orders += values["OrderCount"]
            total_units += values["UnitsSold"]
            total_revenue += values["TotalRevenue"]

        writer.writerow([
            "TOTAL",
            total_orders,
            total_units,
            total_revenue
        ])

    print("\nRevenue report generated successfully!")
    print("Output:", output_file)

    return output_file

