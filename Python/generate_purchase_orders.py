"""Synthetic purchase order generator (simulated procurement dataset).

IMPORTANT: This script generates synthetic data for educational and analytical
demonstration only. Do not overwrite existing raw datasets unless you intend
to regenerate the simulation from scratch.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data" / "Raw"

CATEGORIES = ["Electronics", "Packaging", "Raw Materials", "Components", "MRO"]
STATUSES = ["Open", "Closed", "Partially Received"]
COLUMNS = [
    "po_id",
    "supplier_id",
    "order_date",
    "expected_delivery_date",
    "actual_delivery_date",
    "quantity_ordered",
    "quantity_received",
    "unit_cost",
    "order_status",
    "item_category",
]


def generate_orders(suppliers: list[dict], num_orders: int = 1200, seed: int = 42) -> list[dict]:
    """Generate deterministic synthetic purchase orders for the year 2025."""
    random.seed(seed)
    start_date = date(2025, 1, 1)
    orders = []

    for i in range(1, num_orders + 1):
        supplier = random.choice(suppliers)
        order_date = start_date + timedelta(days=random.randint(0, 364))
        lead_time = random.randint(5, 30)
        expected_date = order_date + timedelta(days=lead_time)
        quantity_ordered = random.randint(30, 1200)
        unit_cost = round(random.uniform(4, 250), 2)
        delay = random.randint(-3, 15)
        actual_date = expected_date + timedelta(days=delay)

        if random.random() < 0.25:
            quantity_received = int(quantity_ordered * random.uniform(0.55, 0.95))
        else:
            quantity_received = quantity_ordered

        if random.random() < 0.025:
            quantity_received = 0

        actual_delivery_date = "" if random.random() < 0.03 else actual_date.isoformat()

        orders.append(
            {
                "po_id": f"PO{i:05d}",
                "supplier_id": supplier["supplier_id"],
                "order_date": order_date.isoformat(),
                "expected_delivery_date": expected_date.isoformat(),
                "actual_delivery_date": actual_delivery_date,
                "quantity_ordered": quantity_ordered,
                "quantity_received": quantity_received,
                "unit_cost": unit_cost,
                "order_status": random.choice(STATUSES),
                "item_category": random.choice(CATEGORIES),
            }
        )

    return orders


def main() -> None:
    """Read suppliers master data and write synthetic purchase_orders.csv."""
    supplier_file = DATA_DIR / "suppliers.csv"
    output_file = DATA_DIR / "purchase_orders.csv"

    with open(supplier_file, "r", newline="", encoding="utf-8") as file:
        suppliers = list(csv.DictReader(file))

    orders = generate_orders(suppliers)

    with open(output_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(orders)

    print("Purchase order dataset created successfully!")
    print("Total purchase orders:", len(orders))
    print("Output file:", output_file)


if __name__ == "__main__":
    main()
