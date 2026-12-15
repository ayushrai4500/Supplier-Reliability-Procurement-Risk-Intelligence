"""Generate Oracle FreeSQL INSERT ALL batches from cleaned purchase orders CSV."""

from pathlib import Path
import sys
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_FILE = BASE_DIR / "Data" / "Processed" / "purchase_orders_cleaned.csv"
OUTPUT_FILE = BASE_DIR / "SQL" / "03_purchase_orders_inserts.sql"


def sql_string(value) -> str:
    """Format a Python value as an Oracle SQL string literal or NULL."""
    if pd.isna(value):
        return "NULL"
    return "'" + str(value).replace("'", "''") + "'"


def sql_date(value) -> str:
    """Format a date value as an Oracle TO_DATE(...) expression or NULL."""
    if pd.isna(value):
        return "NULL"
    formatted = pd.to_datetime(value).strftime("%Y-%m-%d")
    return f"TO_DATE('{formatted}', 'YYYY-MM-DD')"


def sql_int(value) -> str:
    """Format a numeric value as an integer literal or NULL."""
    if pd.isna(value):
        return "NULL"
    return str(int(value))


def sql_float(value) -> str:
    """Format a numeric value as a rounded 2-decimal literal or NULL."""
    if pd.isna(value):
        return "NULL"
    return str(round(float(value), 2))


def generate_insert_script(
    input_file: Path = INPUT_FILE,
    output_file: Path = OUTPUT_FILE,
    batch_size: int = 100,
) -> int:
    """Create batched Oracle INSERT ALL script and return statement batch count."""
    if not input_file.exists():
        raise FileNotFoundError(f"Missing cleaned orders file: {input_file}")

    orders = pd.read_csv(input_file)
    statements = []

    for start in range(0, len(orders), batch_size):
        batch = orders.iloc[start : start + batch_size]
        sql = ["INSERT ALL"]

        for _, row in batch.iterrows():
            values = ", ".join(
                [
                    sql_string(row["po_id"]),
                    sql_string(row["supplier_id"]),
                    sql_date(row["order_date"]),
                    sql_date(row["expected_delivery_date"]),
                    sql_date(row["actual_delivery_date"]),
                    sql_int(row["quantity_ordered"]),
                    sql_int(row["quantity_received"]),
                    sql_float(row["unit_cost"]),
                    sql_string(row["order_status"]),
                    sql_string(row["item_category"]),
                ]
            )
            sql.append(f"INTO purchase_orders VALUES ({values})")

        sql.append("SELECT 1 FROM dual;")
        statements.append("\n".join(sql))

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n\n".join(statements))
        file.write("\n\nCOMMIT;\n")

    print("SQL import script generated successfully!")
    print("Total purchase orders:", len(orders))
    print("SQL batches generated:", len(statements))
    print("Output file:", output_file)
    return len(statements)


if __name__ == "__main__":
    try:
        generate_insert_script()
    except Exception as exc:
        print(f"SQL generation error: {exc}", file=sys.stderr)
        sys.exit(1)
