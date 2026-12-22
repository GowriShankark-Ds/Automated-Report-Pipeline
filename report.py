import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

# Project directory
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "sales_data.csv"
OUTPUT_FILE = BASE_DIR / "weekly_report.csv"

# Required columns
REQUIRED_COLUMNS = [
    "date",
    "product",
    "quantity",
    "unit_price",
    "unit_cost"
]


def load_sales_data():

    # Check whether CSV exists
    if not INPUT_FILE.exists():
        raise FileNotFoundError("sales_data.csv was not found!")

    # Read CSV
    try:
        sales = pd.read_csv(INPUT_FILE)
    except pd.errors.EmptyDataError:
        raise ValueError("The sales CSV file is empty.")

    # Check empty dataset
    if sales.empty:
        raise ValueError("No sales records found!")

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in sales.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    sales = sales[REQUIRED_COLUMNS].copy()

    # Clean product names
    sales["product"] = sales["product"].astype("string").str.strip()
    sales.loc[sales["product"] == "", "product"] = pd.NA

    # Convert dates
    sales["date"] = pd.to_datetime(
        sales["date"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "quantity",
        "unit_price",
        "unit_cost"
    ]

    for col in numeric_columns:
        sales[col] = pd.to_numeric(
            sales[col],
            errors="coerce"
        )

    # Check missing or invalid values
    invalid_rows = sales[REQUIRED_COLUMNS].isna().any(axis=1)

    if invalid_rows.any():
        row_numbers = (sales.index[invalid_rows] + 2).tolist()
        raise ValueError(
            f"Missing or invalid values in CSV rows: {row_numbers}"
        )

    # Check infinite numeric values
    finite_rows = np.isfinite(
        sales[numeric_columns].to_numpy(dtype=float)
    ).all(axis=1)

    if not finite_rows.all():
        row_numbers = (sales.index[~finite_rows] + 2).tolist()
        raise ValueError(
            f"Invalid numeric values in CSV rows: {row_numbers}"
        )

    # Quantity must be positive
    if (sales["quantity"] <= 0).any():
        raise ValueError("Quantity must be greater than zero.")

    # Quantity must be a whole number
    if (sales["quantity"] % 1 != 0).any():
        raise ValueError("Quantity must be a whole number.")

    # Prices and costs cannot be negative
    if (sales[["unit_price", "unit_cost"]] < 0).any().any():
        raise ValueError("Price and cost cannot be negative.")

    sales["quantity"] = sales["quantity"].astype(int)

    print("Data validation successful!")

    return sales


def generate_report():

    sales = load_sales_data()

    # Calculate revenue
    sales["revenue"] = (
        sales["quantity"] * sales["unit_price"]
    )

    # Calculate profit
    sales["profit"] = (
        sales["revenue"] -
        sales["quantity"] * sales["unit_cost"]
    )

    # Calculate totals
    total_revenue = sales["revenue"].sum()
    total_profit = sales["profit"].sum()

    # Generate weekly report
    weekly_report = pd.DataFrame({

    "total_transactions": [len(sales)],

    "total_units_sold": [
        sales["quantity"].sum()
    ],

    "total_revenue": [total_revenue],

    "total_profit": [total_profit],

    "generated_at": [
        datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).strftime("%Y-%m-%d %H:%M:%S")
    ]

})

    # Save report
    weekly_report.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\n========== WEEKLY SALES REPORT ==========")

    print(f"Total Transactions: {len(sales)}")

    print(f"Total Units Sold: {sales['quantity'].sum()}")

    print(f"Total Revenue: ₹{total_revenue:,.2f}")

    print(f"Total Profit: ₹{total_profit:,.2f}")

    print("\nWeekly report saved successfully!")


if __name__ == "__main__":

    try:
        generate_report()

    except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
        print(f"\nERROR: {error}")
        raise SystemExit(1)