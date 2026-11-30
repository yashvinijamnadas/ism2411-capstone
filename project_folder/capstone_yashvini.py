"""
ISM2411 Capstone - Retail Store Sales Analysis
Author: Yashvini Jamnadas
Date:   December 2026

Dataset: capstone_retail.csv (Retail Store Sales card on the course site)

Business Questions:
  1. Which product category drives the most revenue, and is it the same in every region?
  2. Is there a seasonal pattern? Which months beat the monthly average, and by how much?
  3. How do the customer segments (Consumer, Corporate, Home Office) differ in average order size?
  4. What share of revenue comes from the top 10% of orders?

AI Disclosure: Claude (Anthropic) was used for Python syntax help while writing and
debugging this script (cleaning steps, groupby/pivot syntax, and matplotlib chart
formatting). The dataset choice, business questions, interpretation of the findings,
and the written report are my own.

Run it from inside project_folder/:   python capstone_yashvini.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # draw charts to files without opening windows
import matplotlib.pyplot as plt

# Resolve paths relative to this file so the script runs from any folder
BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "data" / "capstone_retail.csv"
CLEAN_FILE = BASE / "data" / "clean_data.csv"
CHARTS = BASE / "charts"
CHARTS.mkdir(exist_ok=True)

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)


def banner(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)


def save_chart(fig, name):
    """Apply tight_layout and save the chart as a PNG before closing it."""
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  saved chart -> charts/{name}")


# -- 1. LOAD -----------------------------------------------------------------
banner("1. LOAD")
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# Data quality issues found on inspection (before cleaning):
#   - Column names have spaces and capitals ("Order Date")
#   - Order Date: 17 blanks, junk ("pending", "unknown", "00/00/0000"), and some
#     dates typed another way ("01/14/2025", "January 5 2025")
#   - Unit Price is text with "$" and ","; returns are written "-$14.99"
#   - Product Category has wrong capitals, extra spaces, and two misspellings
#     ("Electronix", "furnitu re")
#   - Region is blank in 134 rows; Quantity Sold is blank in 107 rows
#   - 40 exact duplicate rows
#   - Quantity Sold has impossible values: 9999 (placeholder) and 0


# -- 2. CLEAN ----------------------------------------------------------------
banner("2. CLEAN")

# Standardize column names so they are easy to type in code
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
print("Columns:", df.columns.tolist())

# Remove exact duplicates first. A duplicated row is the same order entered
# twice, so keeping it would double count that order's revenue.
before = len(df)
df = df.drop_duplicates()
print("Duplicate rows removed:", before - len(df))

# Parse dates. format="mixed" reads the "01/14/2025" and "January 5 2025"
# styles as real dates; junk like "pending" becomes NaT.
df["order_date"] = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")
print("Dates that could not be parsed (NaT):", df["order_date"].isna().sum())

# Drop rows without a usable date. Question 2 is about months, and a sale we
# can't place in time can't be counted in any month.
df = df.dropna(subset=["order_date"])

# Convert unit_price from text to a number: "$1,299.00" -> 1299.0 and
# "-$45.00" -> -45.0. Negative prices are returns, so they are kept.
df["unit_price"] = (
    df["unit_price"].str.replace("$", "", regex=False)
                    .str.replace(",", "", regex=False)
                    .astype(float)
)

# Remove impossible quantities. 9999 is a placeholder someone typed, not a
# real order, and an order of 0 units is not a sale. Both would distort totals.
impossible = df["quantity_sold"].isin([9999, 0])
print("Impossible quantity rows removed (9999 or 0):", int(impossible.sum()))
df = df[~impossible]

# Fill missing quantity_sold with the median (about 2% of rows). The median
# is used instead of the mean because a few very large orders pull the mean up.
median_qty = df["quantity_sold"].median()
df["quantity_sold"] = df["quantity_sold"].fillna(median_qty).astype(int)
print("Missing quantities filled with the median:", median_qty)

# Fix category typos: clean capitals and spaces first, then map the two
# misspellings value_counts() shows to the correct names.
df["product_category"] = df["product_category"].str.strip().str.title()
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)
print("Categories:", sorted(df["product_category"].unique()))

# Missing region: label it "Unknown" instead of dropping the row. The sale is
# real and still counts toward category totals; the region chart in
# Question 1 leaves "Unknown" out because it isn't a real region.
df["region"] = df["region"].str.strip().str.title().fillna("Unknown")
df["customer_segment"] = df["customer_segment"].str.strip().str.title()

print("Clean shape:", df.shape)


# -- 3. DERIVED COLUMNS ------------------------------------------------------
banner("3. DERIVED COLUMNS")
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter
df["is_return"] = df["unit_price"] < 0          # negative price = a return
print(f"Returns: {int(df['is_return'].sum())} rows "
      f"({df['is_return'].mean() * 100:.1f}%)")


# -- 4. DESCRIPTIVE SUMMARY --------------------------------------------------
banner("4. DESCRIPTIVE SUMMARY")
print(df[["unit_price", "quantity_sold", "revenue"]].describe().round(2))
print("\nDate range:", df["order_date"].min().date(), "to", df["order_date"].max().date())
print(f"Net revenue (returns subtracted): ${df['revenue'].sum():,.2f}")
print(f"Gross sales (returns excluded):   ${df.loc[~df['is_return'], 'revenue'].sum():,.2f}")
print(f"Money refunded on returns:        ${-df.loc[df['is_return'], 'revenue'].sum():,.2f}")
print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False).round(2))


# -- 5. BUSINESS QUESTION 1 --------------------------------------------------
# Which product category drives the most revenue, and is it the same in
# every region?
banner("Q1. Top revenue category, and is it the same in every region?")

cat_rev = df.groupby("product_category")["revenue"].sum().sort_values(ascending=False)
total_rev = cat_rev.sum()
for cat, value in cat_rev.items():
    print(f"  {cat:<16} ${value:>12,.2f}  ({value / total_rev * 100:4.1f}%)")

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(cat_rev.index, cat_rev.values, color="#2a6f97")
ax.set_title("Net Revenue by Product Category (2025)")
ax.set_xlabel("Product Category")
ax.set_ylabel("Net Revenue (USD)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.tick_params(axis="x", rotation=20)
for i, value in enumerate(cat_rev.values):
    ax.text(i, value, f"${value / 1000:,.0f}k", ha="center", va="bottom", fontsize=9)
save_chart(fig, "q1_revenue_by_category.png")
# Finding: Electronics is the top category by a wide margin at $823,584 (41.4% of
# revenue) -- more than double the next category, Furniture ($323,413, 16.3%).

# Leading category inside each real region ("Unknown" left out)
known = df[df["region"] != "Unknown"]
pivot = known.pivot_table(index="product_category", columns="region",
                          values="revenue", aggfunc="sum", fill_value=0)
print("\nTop category in each region:")
for region in pivot.columns:
    print(f"  {region:<6} -> {pivot[region].idxmax()} (${pivot[region].max():,.0f})")
print("Same leader in every region?", pivot.idxmax().nunique() == 1)

fig, ax = plt.subplots(figsize=(11, 5.5))
cats = cat_rev.index.tolist()
regions = sorted(pivot.columns)
x = np.arange(len(cats))
width = 0.2
colors = ["#1b4965", "#2a6f97", "#62b6cb", "#a8dadc"]
for i, region in enumerate(regions):
    ax.bar(x + (i - 1.5) * width, pivot.loc[cats, region], width,
           label=region, color=colors[i])
ax.set_title("Net Revenue by Category, Split by Region (2025)")
ax.set_xlabel("Product Category")
ax.set_ylabel("Net Revenue (USD)")
ax.set_xticks(x, cats, rotation=20)
ax.yaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.legend(title="Region")
save_chart(fig, "q1_revenue_by_category_region.png")
# Finding: The lead is consistent -- Electronics is the #1 category in all four
# regions, and the West is its strongest market at $310,465.


# -- 6. BUSINESS QUESTION 2 --------------------------------------------------
# Is there a seasonal pattern? Which months beat the monthly average?
banner("Q2. Seasonal pattern - which months beat the average?")

# Gross sales (returns excluded) so refunds don't blur the buying pattern
month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
monthly = (df[~df["is_return"]].groupby("month")["revenue"].sum()
           .reindex(range(1, 13), fill_value=0))
avg = monthly.mean()
print(f"Average monthly gross sales: ${avg:,.0f}")
for m, value in monthly.items():
    flag = "above" if value > avg else "below"
    print(f"  {month_labels[m - 1]}  ${value:>10,.0f}  ({value / avg * 100 - 100:+.0f}% vs avg, {flag})")

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(month_labels, monthly.values, marker="o", color="#2a6f97", linewidth=2)
ax.axhline(avg, color="#e76f51", linestyle="--", label=f"Monthly average (${avg / 1000:,.0f}k)")
ax.fill_between(month_labels, monthly.values, avg,
                where=(monthly.values > avg), color="#2a6f97", alpha=0.15)
ax.set_title("Gross Sales by Month (2025)")
ax.set_xlabel("Month")
ax.set_ylabel("Gross Sales (USD)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.legend()
save_chart(fig, "q2_monthly_seasonality.png")
# Finding: Sales climb toward year-end: five months beat the $168,927 average
# (Jun, Aug, Oct, Nov, Dec), peaking in December at $216,243 (+28%), while
# January is the slowest month at $123,577 (-27%).


# -- 7. BUSINESS QUESTION 3 --------------------------------------------------
# How do the customer segments differ in average order size?
banner("Q3. Average order size by customer segment")

# Sales only: a return isn't an order size, so including returns would
# understate how much each segment buys.
sales = df[~df["is_return"]]
seg = (sales.groupby("customer_segment")
            .agg(avg_order_value=("revenue", "mean"),
                 avg_units=("quantity_sold", "mean"),
                 orders=("revenue", "count"))
            .sort_values("avg_order_value", ascending=False))
print(seg.round(2).to_string())

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(seg.index, seg["avg_order_value"], color="#386641")
ax.set_title("Average Order Value by Customer Segment (2025)")
ax.set_xlabel("Customer Segment")
ax.set_ylabel("Average Order Value (USD)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v:,.0f}")
for bar, value in zip(bars, seg["avg_order_value"]):
    ax.text(bar.get_x() + bar.get_width() / 2, value, f"${value:,.0f}",
            ha="center", va="bottom", fontsize=9)
save_chart(fig, "q3_avg_order_by_segment.png")
# Finding: Corporate places the largest orders by far -- $651 on average (5.4
# units), roughly double Home Office ($339) and Consumer ($319).


# -- 8. BUSINESS QUESTION 4 --------------------------------------------------
# What share of revenue comes from the top 10% of orders?
banner("Q4. Share of sales from the top 10% of orders")

ordered = sales["revenue"].sort_values(ascending=False).reset_index(drop=True)
n_top = int(len(ordered) * 0.10)
top_share = ordered.head(n_top).sum() / ordered.sum() * 100
print(f"Orders (returns excluded): {len(ordered):,}")
print(f"Top 10% ({n_top:,} orders) = {top_share:.1f}% of gross sales")

cumulative = ordered.cumsum() / ordered.sum() * 100
pct_orders = np.arange(1, len(ordered) + 1) / len(ordered) * 100
fig, ax = plt.subplots(figsize=(9, 5.5))
ax.plot(pct_orders, cumulative.values, color="#9d0208", linewidth=2)
ax.axvline(10, color="#555", linestyle="--")
ax.axhline(top_share, color="#555", linestyle="--")
ax.plot(10, top_share, "o", color="#9d0208")
ax.annotate(f"Top 10% of orders\n= {top_share:.0f}% of sales",
            xy=(10, top_share), xytext=(28, top_share - 22),
            arrowprops=dict(arrowstyle="->"), fontsize=10)
ax.set_title("Sales Concentration: Cumulative Share of Gross Sales (2025)")
ax.set_xlabel("Share of Orders, Largest First (%)")
ax.set_ylabel("Cumulative Share of Gross Sales (%)")
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
save_chart(fig, "q4_revenue_concentration.png")
# Finding: Sales are highly concentrated -- the top 10% of orders (474 orders)
# generate 50.4% of gross sales, so half the revenue rests on a small set of
# high-value transactions.


# -- 9. SAVE CLEAN DATA ------------------------------------------------------
banner("9. SAVE CLEAN DATA")
df.to_csv(CLEAN_FILE, index=False)
print(f"Clean data saved to data/clean_data.csv ({len(df)} rows, {df.shape[1]} columns)")
print("\nCapstone complete.")
