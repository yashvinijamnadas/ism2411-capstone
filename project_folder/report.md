# Retail Store Sales — Capstone Report

**Author:** Yashvini Jamnadas · **Course:** ISM2411 · **Dataset:** Retail Store Sales (2025)

> Draft built from the script's output — reword in your own voice before exporting to PDF.

## Data preparation

The raw file held **5,000 rows** with the data-quality problems typical of an operational
export: column names with spaces and capitals, dates with 17 blanks plus unreadable junk
(`pending`, `unknown`, `00/00/0000`) and mixed formats, unit prices stored as text (`$1,299.00`,
returns as `-$14.99`), category misspellings (`Electronix`, `furnitu re`) and inconsistent
casing/spacing, 134 blank regions, 107 blank quantities, 40 exact duplicate rows, and impossible
quantities (9,999 placeholders and 0).

Cleaning removed **107 rows** (5,000 → **4,893**): 40 exact duplicates, 41 rows with unreadable
dates, and 26 rows with impossible quantities. Missing quantities were filled with the median (2)
and missing regions labeled "Unknown" rather than dropped, so valid sales still counted. Returns
(negative prices) were kept as real events. Final figures: **\$2.03M gross sales**, \$39,753
refunded on returns, **\$1.99M net revenue**.

## Business questions and findings

**1. Which product category drove the most revenue, and was it the same in every region?**
Electronics led by a wide margin at **\$823,584 — 41.4%** of revenue, more than double the next
category, Furniture (\$323,413, 16.3%). The lead was **consistent across all four regions**:
Electronics was the top category in East, North, South, and West, with the **West its strongest
market at \$310,465**.

![Revenue by category](charts/q1_revenue_by_category.png)
![Revenue by category and region](charts/q1_revenue_by_category_region.png)

**2. Is there a seasonal pattern? Which months beat the monthly average?**
Average monthly gross sales were **\$168,927**. Five months beat it — June, August, October,
November, and December — with sales climbing through the fourth quarter. **December peaked at
\$216,243 (+28%)**, with November just behind (+27%), while **January was the slowest month at
\$123,577 (−27%)**.

![Monthly seasonality](charts/q2_monthly_seasonality.png)

**3. How do customer segments differ in average order size?**
Order sizes differ sharply. **Corporate** averaged **\$651 per order** (5.4 units) — roughly
double **Home Office** (\$339, 2.8 units) and **Consumer** (\$319, 2.6 units). Corporate buys in
larger quantities per order even though Consumer places the most orders (2,546).

![Average order value by segment](charts/q3_avg_order_by_segment.png)

**4. What share of revenue comes from the top-tier orders?**
Sales are highly concentrated: the **top 10% of orders (474 of 4,747) generate 50.4% of gross
sales**. Half the revenue rests on a small set of high-value transactions.

![Revenue concentration](charts/q4_revenue_concentration.png)

## Recommendation

Revenue depends on one category and a thin band of large orders, so effort should follow the
money. **Weight inventory and marketing toward Electronics** — 41% of revenue and the leader in
every region — and stock it deepest in the **West**, its strongest market. **Plan staffing and
inventory around the Q4 peak** (October–December run well above average, with December ~28% over
a typical month) and expect a slow January. Finally, because the **top 10% of orders drive half
of all sales and Corporate buyers place the largest orders**, a dedicated key-account program for
Corporate customers would protect the most concentrated — and most valuable — part of the business.
