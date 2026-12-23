import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "weekly_sales_history.csv"
OUTPUT_FILE = BASE_DIR / "forecast_report.txt"
CSV_OUTPUT = BASE_DIR / "forecast_result.csv"
CHART_FILE = BASE_DIR / "forecast_chart.png"
BACKTEST_FILE = BASE_DIR / "backtest_results.csv"


def load_sales_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError("Sales history file not found!")

    sales = pd.read_csv(INPUT_FILE)

    required_columns = ["week_ending", "total_revenue"]

    if not all(col in sales.columns for col in required_columns):
        raise ValueError("Required columns are missing!")

    if sales.empty:
        raise ValueError("Sales dataset is empty!")

    sales["week_ending"] = pd.to_datetime(
        sales["week_ending"],
        errors="coerce"
    )

    sales["total_revenue"] = pd.to_numeric(
        sales["total_revenue"],
        errors="coerce"
    )

    if sales.isnull().any().any():
        raise ValueError("Invalid or missing values found!")

    if (sales["total_revenue"] < 0).any():
        raise ValueError("Revenue cannot be negative!")

    if sales["week_ending"].duplicated().any():
        raise ValueError("Duplicate weekly dates found!")

    sales = sales.sort_values("week_ending").reset_index(drop=True)

    return sales


# ---------------- BACKTESTING ----------------

def run_backtesting(sales):

    results = []

    for i in range(4, len(sales)):

        previous_weeks = sales.iloc[i-4:i]

        actual_revenue = float(
            sales.iloc[i]["total_revenue"]
        )

        predicted_revenue = float(
            previous_weeks["total_revenue"].mean()
        )

        absolute_error = abs(
            actual_revenue - predicted_revenue
        )

        percentage_error = (
            (absolute_error / abs(actual_revenue)) * 100
            if actual_revenue != 0 else float("nan")
        )

        results.append({

            "week_ending": sales.iloc[i]["week_ending"],

            "actual_revenue": actual_revenue,

            "predicted_revenue": predicted_revenue,

            "absolute_error": absolute_error,

            "percentage_error": percentage_error

        })

    backtest_df = pd.DataFrame(results)

    if backtest_df.empty:
        raise ValueError("Insufficient data for backtesting!")

    backtest_df.to_csv(
        BACKTEST_FILE,
        index=False
    )

    mae = backtest_df["absolute_error"].mean()

    mape = backtest_df["percentage_error"].mean()

    return backtest_df, mae, mape


# ---------------- MAIN FORECAST ----------------

def generate_forecast():

    sales = load_sales_data()

    if len(sales) < 5:
        raise ValueError(
            "At least five weeks are required for backtesting!"
        )

    # Perform historical backtesting
    backtest_df, mae, mape = run_backtesting(sales)

    # Calculate next week's forecast
    recent_sales = sales.tail(4)

    forecast = recent_sales["total_revenue"].mean()

    next_week = (
        sales["week_ending"].max() +
        pd.Timedelta(days=7)
    )

    last_week_sales = sales.iloc[-1]["total_revenue"]

    change = (
        ((forecast - last_week_sales) / last_week_sales) * 100
        if last_week_sales != 0 else 0
    )

    # Save forecast result
    result = pd.DataFrame({

        "forecast_week": [next_week.date()],

        "forecast_revenue": [round(forecast, 2)],

        "method": ["4-Week Moving Average"],

        "backtest_mae": [round(mae, 2)],

        "backtest_mape": [round(mape, 2)]

    })

    result.to_csv(CSV_OUTPUT, index=False)

    # ---------------- VISUALIZATION ----------------

    plt.figure(figsize=(11, 5))

    plt.plot(
        sales["week_ending"],
        sales["total_revenue"],
        marker="o",
        label="Actual Revenue"
    )

    plt.scatter(
        next_week,
        forecast,
        marker="*",
        s=200,
        label="Forecast Revenue"
    )

    plt.plot(
        [sales["week_ending"].iloc[-1], next_week],
        [last_week_sales, forecast],
        linestyle="--",
        label="Forecast Direction"
    )

    plt.title("Weekly Sales Revenue Forecast")

    plt.xlabel("Week")

    plt.ylabel("Revenue (INR)")

    plt.legend()

    plt.grid(True)

    plt.gca().xaxis.set_major_formatter(
        mdates.DateFormatter("%d %b")
    )

    plt.gcf().autofmt_xdate()

    plt.tight_layout()

    plt.savefig(CHART_FILE, dpi=300)

    plt.close()

    # ---------------- BUSINESS OWNER REPORT ----------------

    report_text = f"""
WEEKLY BUSINESS SALES FORECAST
==========================================

BUSINESS: Electronics Retail Store

FORECAST PERIOD
------------------------------------------
Upcoming week ending: {next_week.date()}

1. EXECUTIVE SUMMARY
------------------------------------------
The business is expected to generate approximately
INR {forecast:,.2f} in revenue next week.

2. RECENT SALES PERFORMANCE
------------------------------------------
Historical weeks analysed: {len(sales)}

Last week's revenue:
INR {last_week_sales:,.2f}

Four-week average revenue:
INR {forecast:,.2f}

3. FORECAST RESULTS
------------------------------------------
Predicted revenue: INR {forecast:,.2f}

Expected change from last week: {change:.2f}%

4. BACKTESTING RESULTS
------------------------------------------
Historical test periods: {len(backtest_df)}

Mean Absolute Error (MAE):
INR {mae:,.2f}

Mean Absolute Percentage Error (MAPE):
{mape:.2f}%

The backtest estimates how far historical predictions
were from actual revenue.

5. RECOMMENDATIONS FOR THE OWNER
------------------------------------------
- Use the forecast as a starting point for inventory planning.
- Monitor actual revenue against predicted revenue.
- Avoid major purchasing decisions based on one forecast.
- Update the forecast every week with new sales data.

6. FORECASTING METHOD
------------------------------------------
Method: Four-Week Moving Average.

The model calculates the average revenue of the
latest four weeks to estimate the following week.

7. FORECAST LIMITATIONS
------------------------------------------
This is a basic statistical forecasting model.

It does not account for seasonality, promotions,
market changes or unexpected customer demand.

The backtesting results are based on illustrative
sample data and do not establish real business accuracy.

The historical dataset contains illustrative sample
data, not verified business records.

==========================================
Prepared using Python, Pandas and Matplotlib.
END OF REPORT
"""

    OUTPUT_FILE.write_text(
        report_text,
        encoding="utf-8"
    )

    # ---------------- DISPLAY RESULTS ----------------

    print("\nFORECAST GENERATED SUCCESSFULLY!")
    print("----------------------------------")

    print(f"Forecast Week: {next_week.date()}")

    print(f"Predicted Revenue: INR {forecast:,.2f}")

    print(f"Expected Change: {change:.2f}%")

    print("----------------------------------")

    print("\nBACKTESTING RESULTS")

    print(f"Test Periods: {len(backtest_df)}")

    print(f"MAE: INR {mae:,.2f}")

    print(f"MAPE: {mape:.2f}%")

    print("----------------------------------")

    print("\nAll reports generated successfully!")


if __name__ == "__main__":

    try:
        generate_forecast()

    except (ValueError, FileNotFoundError, pd.errors.ParserError) as error:
        print(f"ERROR: {error}")