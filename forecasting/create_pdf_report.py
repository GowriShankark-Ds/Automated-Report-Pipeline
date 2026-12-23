import pandas as pd

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)


# ---------------- FILE PATHS ----------------

BASE_DIR = Path(__file__).resolve().parent

HISTORY_FILE = BASE_DIR / "weekly_sales_history.csv"
FORECAST_FILE = BASE_DIR / "forecast_result.csv"
BACKTEST_FILE = BASE_DIR / "backtest_results.csv"
CHART_FILE = BASE_DIR / "forecast_chart.png"

PDF_FILE = BASE_DIR / "forecast_business_report.pdf"


# ---------------- CHECK FILES ----------------

required_files = [
    HISTORY_FILE,
    FORECAST_FILE,
    BACKTEST_FILE,
    CHART_FILE
]

for file in required_files:

    if not file.exists():
        raise FileNotFoundError(
            f"Required file not found: {file.name}. "
            "Run forecast.py first."
        )


# ---------------- LOAD DATA ----------------

sales = pd.read_csv(HISTORY_FILE)

forecast_data = pd.read_csv(FORECAST_FILE)

backtest = pd.read_csv(BACKTEST_FILE)

if sales.empty or forecast_data.empty or backtest.empty:
    raise ValueError("One or more input datasets are empty.")


forecast = float(
    forecast_data.loc[0, "forecast_revenue"]
)

forecast_date = forecast_data.loc[0, "forecast_week"]

last_week_sales = float(
    sales.iloc[-1]["total_revenue"]
)

mae = backtest["absolute_error"].mean()

mape = backtest["percentage_error"].mean()

expected_change = (
    ((forecast - last_week_sales) / last_week_sales) * 100
    if last_week_sales != 0 else 0
)


# ---------------- PDF CONFIGURATION ----------------

document = SimpleDocTemplate(
    str(PDF_FILE),
    pagesize=A4,
    rightMargin=16 * mm,
    leftMargin=16 * mm,
    topMargin=14 * mm,
    bottomMargin=16 * mm
)

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="MainTitle",
    parent=styles["Title"],
    fontSize=20,
    leading=25,
    textColor=colors.HexColor("#14213D"),
    alignment=TA_CENTER,
    spaceAfter=5
))

styles.add(ParagraphStyle(
    name="Subtitle",
    parent=styles["Normal"],
    fontSize=9,
    textColor=colors.HexColor("#64748B"),
    alignment=TA_CENTER,
    spaceAfter=12
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading2"],
    fontSize=11,
    leading=14,
    textColor=colors.HexColor("#14213D"),
    spaceBefore=8,
    spaceAfter=5
))

styles.add(ParagraphStyle(
    name="BodyTextCustom",
    parent=styles["BodyText"],
    fontSize=8.5,
    leading=12,
    spaceAfter=4
))

styles.add(ParagraphStyle(
    name="SmallText",
    parent=styles["BodyText"],
    fontSize=7.5,
    leading=10,
    textColor=colors.HexColor("#475569")
))


# ---------------- BUILD REPORT ----------------

story = []

# Title

story.append(Paragraph(
    "BUSINESS SALES FORECAST",
    styles["MainTitle"]
))

story.append(Paragraph(
    "Weekly Revenue Forecast | Electronics Retail Store",
    styles["Subtitle"]
))


# Executive Summary

story.append(Paragraph(
    "1. EXECUTIVE SUMMARY",
    styles["SectionHeading"]
))

story.append(Paragraph(
    f"The business is projected to generate approximately "
    f"<b>INR {forecast:,.2f}</b> in revenue for the week ending "
    f"<b>{forecast_date}</b>. This estimate uses a four-week "
    f"moving average calculated from historical weekly revenue.",
    styles["BodyTextCustom"]
))


# KPI Cards

kpi_data = [
    [
        Paragraph("FORECAST REVENUE", styles["SmallText"]),
        Paragraph("LAST WEEK'S REVENUE", styles["SmallText"]),
        Paragraph("EXPECTED CHANGE", styles["SmallText"]),
        Paragraph("BACKTEST MAPE", styles["SmallText"])
    ],
    [
        Paragraph(
            f"<b>INR {forecast:,.0f}</b>",
            styles["BodyTextCustom"]
        ),
        Paragraph(
            f"<b>INR {last_week_sales:,.0f}</b>",
            styles["BodyTextCustom"]
        ),
        Paragraph(
            f"<b>{expected_change:.2f}%</b>",
            styles["BodyTextCustom"]
        ),
        Paragraph(
            f"<b>{mape:.2f}%</b>",
            styles["BodyTextCustom"]
        )
    ]
]

kpi_table = Table(
    kpi_data,
    colWidths=[44 * mm] * 4
)

kpi_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
    ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#CBD5E1")),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 8),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
]))

story.append(kpi_table)


# Historical Chart

story.append(Paragraph(
    "2. HISTORICAL SALES AND FORECAST",
    styles["SectionHeading"]
))

chart = Image(
    str(CHART_FILE),
    width=175 * mm,
    height=79.5 * mm
)

story.append(chart)

story.append(Paragraph(
    "The chart displays historical weekly revenue and the "
    "estimated revenue for the upcoming week.",
    styles["SmallText"]
))


# Backtesting

story.append(Paragraph(
    "3. FORECAST MODEL PERFORMANCE",
    styles["SectionHeading"]
))

backtest_data = [
    ["Performance Metric", "Result", "Meaning"],
    [
        "Test periods",
        str(len(backtest)),
        "Historical weeks tested"
    ],
    [
        "MAE",
        f"INR {mae:,.2f}",
        "Average absolute prediction error"
    ],
    [
        "MAPE",
        f"{mape:.2f}%",
        "Average absolute percentage error"
    ]
]

backtest_table = Table(
    backtest_data,
    colWidths=[38 * mm, 35 * mm, 97 * mm]
)

backtest_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#14213D")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FAFC")),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("PADDING", (0, 0), (-1, -1), 6),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
]))

story.append(backtest_table)


# Recommendations

story.append(Paragraph(
    "4. RECOMMENDATIONS FOR THE BUSINESS OWNER",
    styles["SectionHeading"]
))

recommendations = [
    "Use the forecast as a baseline when planning inventory purchases.",
    "Monitor actual weekly revenue against the forecast.",
    "Avoid major purchasing decisions based on a single prediction.",
    "Update the forecast regularly as new sales information becomes available."
]

for recommendation in recommendations:

    story.append(Paragraph(
        f"- {recommendation}",
        styles["BodyTextCustom"]
    ))


# Limitations

story.append(Paragraph(
    "5. FORECAST LIMITATIONS",
    styles["SectionHeading"]
))

story.append(Paragraph(
    "This report uses a four-week moving average and 12 weeks of "
    "illustrative sample sales data. Historical backtesting covers "
    f"{len(backtest)} test periods. The reported MAE and MAPE describe "
    "those historical tests only; they do not guarantee future accuracy. "
    "The model does not account for seasonality, promotions, market changes "
    "or unexpected demand. The dataset is not verified business data.",
    styles["SmallText"]
))


# Footer

story.append(Spacer(1, 8))

story.append(Paragraph(
    "Prepared using Python, Pandas, Matplotlib and ReportLab. "
    "Forecasting method: Four-Week Moving Average.",
    styles["SmallText"]
))


# ---------------- GENERATE PDF ----------------

document.build(story)

print("\nPDF REPORT GENERATED SUCCESSFULLY!")

print("----------------------------------")

print(f"Forecast Revenue: INR {forecast:,.2f}")

print(f"MAE: INR {mae:,.2f}")

print(f"MAPE: {mape:.2f}%")

print("----------------------------------")

print(f"PDF Location: {PDF_FILE}")