-- ==============================================================================
-- Coffee Shop Sales & Menu Analytics - SQL Queries
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- QUESTION 1: Top Best-Sellers
-- Which 3 menu items generate the highest total sales volume?
-- Skills used: SUM(), GROUP BY, ORDER BY DESC, LIMIT 3
-- ------------------------------------------------------------------------------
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

-- ------------------------------------------------------------------------------
-- QUESTION 2: Category Revenue Breakdown
-- What percentage of total revenue comes from Beverages vs. Bakery vs. Snacks items?
-- Skills used: INNER JOIN, SUM(quantity * price), GROUP BY category
-- ------------------------------------------------------------------------------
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

-- ------------------------------------------------------------------------------
-- QUESTION 3: Busiest Days
-- Which day of the week brings in the highest daily revenue?
-- Skills used: Date functions (strftime / DAYNAME), GROUP BY
-- ------------------------------------------------------------------------------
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

-- ------------------------------------------------------------------------------
-- QUESTION 4: Low-Performing Items
-- Which menu items have fewer than 5 total sales across the entire period?
-- Skills used: LEFT JOIN, HAVING SUM(quantity) < 5 (handling NULL with COALESCE)
-- ------------------------------------------------------------------------------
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

-- ------------------------------------------------------------------------------
-- BONUS QUERY: Top 5 Best-Selling Items by Revenue (Used for Excel Visual Report Bar Chart)
-- ------------------------------------------------------------------------------
SELECT 
    m.item_name,
    m.category,
    SUM(s.quantity) AS total_units_sold,
    ROUND(SUM(s.quantity * m.price), 2) AS item_revenue
FROM sales s
JOIN menu m ON s.item_id = m.item_id
GROUP BY m.item_id, m.item_name, m.category
ORDER BY item_revenue DESC
LIMIT 5;

-- ------------------------------------------------------------------------------
-- BONUS QUERY: Overall Executive Summary Metrics (Total Revenue, Total Items Sold, AOV)
-- ------------------------------------------------------------------------------
SELECT 
    ROUND(SUM(s.quantity * m.price), 2) AS total_revenue,
    SUM(s.quantity) AS total_items_sold,
    COUNT(DISTINCT s.order_id) AS total_orders,
    ROUND(SUM(s.quantity * m.price) / COUNT(DISTINCT s.order_id), 2) AS average_order_value
FROM sales s
JOIN menu m ON s.item_id = m.item_id;
