# Coffee Shop Sales & Menu Analytics

An end-to-end data analytics project analyzing revenue drivers, product best-sellers, category dynamics, peak operational days, and low-performing menu items for a retail coffee shop.

---

## Executive Summary & Key Analytics Metrics

During the two-week observation period (**October 13 – October 26, 2025**), the coffee shop logged **91 unique transactions** and sold **504 items** across **13 menu offerings**, generating **$2,663.00 in total revenue**.

| Metric | Result | Analytical Takeaway |
| :--- | :---: | :--- |
| **Total Revenue** | **$2,663.00** | Healthy revenue across 14 operational days |
| **Total Items Sold** | **504 units** | Avg 36 items sold per day |
| **Total Orders** | **91 orders** | Avg 6.5 items per order |
| **Average Order Value (AOV)** | **$29.26** | Strong ticket size driven by food + beverage combos |

---
![image alt](https://raw.githubusercontent.com/Shibu45/Coffee-Shop-Sales-Menu-Analytics/c215f53edc03d99b03fcd3a4762c61f211fa0f9d/Screenshot%202026-08-26%20131243.png)

## 4 Key Analytics Questions & SQL Solutions

### Question 1: Top Best-Sellers (by Sales Volume)
*Which 3 menu items generate the highest total sales volume?*

* **SQL Skills Used**: `SUM()`, `GROUP BY`, `ORDER BY DESC`, `LIMIT 3`

```sql
SELECT 
    m.item_id,
    m.item_name,
    m.category,
    SUM(s.quantity) AS total_quantity_sold,
    ROUND(SUM(s.quantity * m.price), 2) AS total_revenue
FROM sales s
JOIN menu m ON s.item_id = m.item_id
GROUP BY m.item_id, m.item_name, m.category
ORDER BY total_quantity_sold DESC
LIMIT 3;
```

#### Results:
1. **Iced Caramel Latte**: 112 units sold | **$616.00 revenue**
2. **Butter Croissant**: 94 units sold | **$352.50 revenue**
3. **Cold Brew Coffee**: 93 units sold | **$441.75 revenue**

---

### Question 2: Category Revenue Breakdown
*What percentage of total revenue comes from Beverages vs. Bakery vs. Snacks items?*

* **SQL Skills Used**: `INNER JOIN`, `SUM(quantity * price)`, `GROUP BY category`, subqueries for percentage calculation

```sql
SELECT 
    m.category,
    SUM(s.quantity) AS total_items_sold,
    ROUND(SUM(s.quantity * m.price), 2) AS category_revenue,
    ROUND(
        SUM(s.quantity * m.price) * 100.0 / (
            SELECT SUM(s2.quantity * m2.price) 
            FROM sales s2 
            JOIN menu m2 ON s2.item_id = m2.item_id
        ), 2
    ) AS revenue_percentage
FROM sales s
INNER JOIN menu m ON s.item_id = m.item_id
GROUP BY m.category
ORDER BY category_revenue DESC;
```

#### Results:
* **Beverage**: 243 units | **$1,226.00 revenue** | **46.04% of total**
* **Snacks**: 101 units | **$813.50 revenue** | **30.55% of total**
* **Bakery**: 160 units | **$623.50 revenue** | **23.41% of total**

---

### Question 3: Busiest Days
*Which day of the week brings in the highest daily revenue?*

* **SQL Skills Used**: Date functions (`strftime('%w')` / `CASE`), `COUNT(DISTINCT)`, `GROUP BY`

```sql
SELECT 
    CASE strftime('%w', s.order_date)
        WHEN '0' THEN 'Sunday'
        WHEN '1' THEN 'Monday'
        WHEN '2' THEN 'Tuesday'
        WHEN '3' THEN 'Wednesday'
        WHEN '4' THEN 'Thursday'
        WHEN '5' THEN 'Friday'
        WHEN '6' THEN 'Saturday'
    END AS day_of_week,
    COUNT(DISTINCT s.order_id) AS total_orders,
    SUM(s.quantity) AS items_sold,
    ROUND(SUM(s.quantity * m.price), 2) AS daily_revenue
FROM sales s
JOIN menu m ON s.item_id = m.item_id
GROUP BY day_of_week, strftime('%w', s.order_date)
ORDER BY daily_revenue DESC;
```

#### Results (Ranked by Revenue):
1. **Saturday**: 15 orders | 125 items | **$672.50 revenue** (AOV: $44.83)
2. **Friday**: 16 orders | 107 items | **$576.00 revenue** (AOV: $36.00)
3. **Sunday**: 12 orders | 70 items | **$384.00 revenue** (AOV: $32.00)
4. **Thursday**: 12 orders | 64 items | **$352.75 revenue** (AOV: $29.40)
5. **Wednesday**: 12 orders | 55 items | **$265.25 revenue** (AOV: $22.10)
6. **Tuesday**: 12 orders | 43 items | **$216.75 revenue** (AOV: $18.06)
7. **Monday**: 12 orders | 40 items | **$195.75 revenue** (AOV: $16.31)

*Insight: Friday through Sunday accounts for **$1,632.50 (61.3%)** of total revenue.*

---

### Question 4: Low-Performing Items
*Which menu items have fewer than 5 total sales across the entire period?*

* **SQL Skills Used**: `LEFT JOIN`, `COALESCE()`, `HAVING SUM(quantity) < 5`

```sql
SELECT 
    m.item_id,
    m.item_name,
    m.category,
    m.price,
    COALESCE(SUM(s.quantity), 0) AS total_quantity_sold,
    ROUND(COALESCE(SUM(s.quantity * m.price), 0), 2) AS total_revenue
FROM menu m
LEFT JOIN sales s ON m.item_id = s.item_id
GROUP BY m.item_id, m.item_name, m.category, m.price
HAVING COALESCE(SUM(s.quantity), 0) < 5
ORDER BY total_quantity_sold ASC;
```

#### Results:
1. **Veggie Pretzel Bites** (Snacks, $4.50): **0 sales** ($0.00 revenue)
2. **Herbal Chamomile Tea** (Beverage, $3.50): **1 sale** ($3.50 revenue)
3. **Matcha Cookie** (Bakery, $3.00): **2 sales** ($6.00 revenue)

---
![image alt](9https://github.com/Shibu45/Coffee-Shop-Sales-Menu-Analytics/blob/main/Screenshot%202026-08-26%20131302.png?raw=true)

## Deliverables & Project Architecture

```
Coffee Shop Sales & Menu Analytics/
├── coffee_shop.db                    # SQLite Database
├── schema.sql                        # Database Table Definitions (menu, sales)
├── seed_data.sql                      # Transaction & Menu Seed SQL
├── setup_db.py                       # Database Setup Python Script
├── queries.sql                       # Complete SQL Analytics Code
├── generate_excel_report.py          # Openpyxl Excel Workbook Generator
├── coffee_shop_sales_analytics.xlsx  # Styled Excel Visual Report & Data
├── index.html                        # Interactive Web Dashboard
├── styles.css                        # Glassmorphic UI Stylesheet
├── app.js                            # Interactive Chart.js Logic
└── README.md                         # Comprehensive Project Documentation
```

### Excel Workbook (`coffee_shop_sales_analytics.xlsx`) Structure
1. **`Executive Dashboard`**: 1-Page Visual Report with 3 KPI Cards, **Bar Chart** (Top 5 Best-Sellers by Revenue), **Pie Chart** (Category Revenue Breakdown), and Manager Recommendations.
2. **`Q1_Top_Bestsellers`**: Top 3 volume items table.
3. **`Q2_Category_Breakdown`**: Category sales volume, revenue, and percentage share.
4. **`Q3_Busiest_Days`**: Daily revenue and AOV by day of week.
5. **`Q4_Low_Performers`**: Underperforming menu items (< 5 sales).
6. **`Raw_Sales_Data`**: Full audit log of transactions.

---

## Strategic Recommendations for Store Manager

1. **Optimize Inventory for Weekend Rush**: Friday to Sunday accounts for 61.3% of sales. Ensure staff schedules and fresh bakery stock peak before Friday morning.
2. **Promote Combo Bundling**: Pair high-margin Beverages (Iced Caramel Latte, Cold Brew) with Bakery items (Butter Croissant) to increase ticket size on weekdays.
3. **Action Underperforming Items**:
   - **Remove or Replace**: Drop *Veggie Pretzel Bites* (0 sales in 2 weeks).
   - **Reposition**: Bundle *Matcha Cookie* with specialty beverages or offer a afternoon tea discount for *Herbal Chamomile Tea*.

---

## How to Run the Project

1. **Rebuild SQLite Database**:
   ```bash
   python setup_db.py
   ```

2. **Execute SQL Queries**:
   ```bash
   python -c "import sqlite3; conn = sqlite3.connect('coffee_shop.db'); ..."
   ```

3. **Generate Excel Visual Report**:
   ```bash
   python generate_excel_report.py
   ```

4. **Launch Interactive Web Dashboard**:
   Open `index.html` in any web browser.
