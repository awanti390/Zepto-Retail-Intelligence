-- 1. Calculate overall sales KPIs

SELECT
    COUNT(*) AS delivered_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    ROUND(SUM(gross_amount), 2) AS gross_sales,
    ROUND(SUM(net_amount), 2) AS total_revenue,
    ROUND(SUM(order_profit), 2) AS total_profit,
    ROUND(SUM(discount_amount), 2) AS total_discount,
    ROUND(AVG(net_amount), 2) AS average_order_value,
    ROUND(
        SUM(order_profit) /
        NULLIF(SUM(net_amount), 0) * 100, 2
    ) AS profit_margin
FROM sales
WHERE order_status = 'Delivered';

-- 2. Analyse monthly revenue and profit trends

SELECT
    DATE_FORMAT(order_date_time, '%Y-%m') AS month,
    COUNT(*) AS total_orders,
    ROUND(SUM(net_amount), 2) AS revenue,
    ROUND(SUM(order_profit), 2) AS profit
FROM sales
WHERE order_status = 'Delivered'
GROUP BY month
ORDER BY month;

-- 3. Calculate month-over-month revenue growth

WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(order_date_time, '%Y-%m') AS month,
        SUM(net_amount) AS revenue
    FROM sales
    WHERE order_status = 'Delivered'
    GROUP BY month
),
previous_sales AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (
            ORDER BY month
        ) AS previous_month_revenue
    FROM monthly_sales
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    ROUND(previous_month_revenue, 2) AS previous_revenue,
    ROUND(
        (revenue - previous_month_revenue) /
        NULLIF(previous_month_revenue, 0) * 100, 2
    ) AS mom_growth_percentage
FROM previous_sales;

-- 4. Analyse category-wise sales and profitability

SELECT
    p.category,
    SUM(s.quantity) AS quantity_sold,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit,
    ROUND(
        SUM(s.order_profit) /
        NULLIF(SUM(s.net_amount), 0) * 100, 2
    ) AS profit_margin
FROM sales s
JOIN products p
    ON s.product_id = p.product_id
WHERE s.order_status = 'Delivered'
GROUP BY p.category
ORDER BY revenue DESC;

-- 5. Calculate category-wise revenue contribution

WITH category_sales AS (
    SELECT
        p.category,
        SUM(s.net_amount) AS revenue
    FROM sales s
    JOIN products p
        ON s.product_id = p.product_id
    WHERE s.order_status = 'Delivered'
    GROUP BY p.category
)
SELECT
    category,
    ROUND(revenue, 2) AS revenue,
    ROUND(
        revenue /
        NULLIF(SUM(revenue) OVER (), 0) * 100, 2
    ) AS revenue_contribution
FROM category_sales
ORDER BY revenue DESC;

-- 6. Analyse customer segment performance

SELECT
    c.customer_segment,
    COUNT(DISTINCT s.customer_id) AS total_customers,
    COUNT(*) AS total_orders,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit,
    ROUND(AVG(s.net_amount), 2) AS average_order_value
FROM sales s
JOIN customers c
    ON s.customer_id = c.customer_id
WHERE s.order_status = 'Delivered'
GROUP BY c.customer_segment
ORDER BY revenue DESC;

-- 7. Identify the top 10% of customers by spending

WITH customer_sales AS (
    SELECT
        customer_id,
        COUNT(*) AS total_orders,
        SUM(net_amount) AS total_spending
    FROM sales
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
),
ranked_customers AS (
    SELECT *,
        NTILE(10) OVER (
            ORDER BY total_spending DESC, customer_id
        ) AS customer_group
    FROM customer_sales
)
SELECT
    customer_id,
    total_orders,
    ROUND(total_spending, 2) AS total_spending
FROM ranked_customers
WHERE customer_group = 1
ORDER BY total_spending DESC;

-- 8. Calculate repeat customer rate

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS total_orders
    FROM sales
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS total_customers,
    SUM(
        CASE WHEN total_orders > 1
        THEN 1 ELSE 0 END
    ) AS repeat_customers,
    ROUND(
        SUM(
            CASE WHEN total_orders > 1
            THEN 1 ELSE 0 END
        ) / NULLIF(COUNT(*), 0) * 100, 2
    ) AS repeat_customer_rate
FROM customer_orders;

-- 9. Analyse payment method preferences

SELECT
    p.payment_method,
    COUNT(*) AS total_orders,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(
        COUNT(*) /
        SUM(COUNT(*)) OVER () * 100, 2
    ) AS order_percentage
FROM sales s
JOIN payments p
    ON s.payment_id = p.payment_id
WHERE s.order_status = 'Delivered'
GROUP BY p.payment_method
ORDER BY total_orders DESC;

-- 10. Analyse promotion performance

SELECT
    p.promotion_type,
    COUNT(*) AS total_orders,
    ROUND(SUM(s.gross_amount), 2) AS gross_sales,
    ROUND(SUM(s.discount_amount), 2) AS total_discount,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit,
    ROUND(
        SUM(s.order_profit) /
        NULLIF(SUM(s.net_amount), 0) * 100, 2
    ) AS profit_margin
FROM sales s
JOIN promotions p
    ON s.promotion_id = p.promotion_id
WHERE s.order_status = 'Delivered'
GROUP BY p.promotion_type
ORDER BY profit DESC;

-- 11. Identify inactive customers

WITH reference_date AS (
    SELECT MAX(DATE(order_date_time)) AS max_date
    FROM sales
),
customer_activity AS (
    SELECT
        customer_id,
        MAX(DATE(order_date_time)) AS last_order_date,
        COUNT(*) AS total_orders,
        SUM(net_amount) AS total_spending
    FROM sales
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
)
SELECT
    c.customer_id,
    c.last_order_date,
    c.total_orders,
    ROUND(c.total_spending, 2) AS total_spending,
    DATEDIFF(
        r.max_date, c.last_order_date
    ) AS inactive_days
FROM customer_activity c
CROSS JOIN reference_date r
WHERE DATEDIFF(r.max_date, c.last_order_date) > 90
ORDER BY inactive_days DESC;

-- 12. Calculate cumulative monthly revenue

WITH monthly_sales AS (
    SELECT
        DATE_FORMAT(order_date_time, '%Y-%m') AS month,
        SUM(net_amount) AS revenue
    FROM sales
    WHERE order_status = 'Delivered'
    GROUP BY month
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    ROUND(
        SUM(revenue) OVER (
            ORDER BY month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_revenue
FROM monthly_sales;

-- 13. Calculate overall operational KPIs

SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT store_id) AS active_stores,
    COUNT(DISTINCT product_id) AS ordered_products,

    SUM(CASE WHEN order_status = 'Delivered'
        THEN 1 ELSE 0 END) AS delivered_orders,

    SUM(CASE WHEN order_status = 'Cancelled'
        THEN 1 ELSE 0 END) AS cancelled_orders,

    SUM(CASE WHEN order_status = 'Returned'
        THEN 1 ELSE 0 END) AS returned_orders,

    ROUND(
        AVG(CASE WHEN order_status = 'Delivered'
            THEN delivery_minutes END), 2
    ) AS avg_delivery_time,

    ROUND(
        SUM(CASE WHEN order_status = 'Cancelled'
            THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0) * 100, 2
    ) AS cancellation_rate,

    ROUND(
        SUM(CASE WHEN order_status = 'Returned'
            THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0) * 100, 2
    ) AS return_rate

FROM sales;

-- 14. Find the top 10 performing stores

SELECT
    st.store_id,
    st.store_name,
    st.city,
    COUNT(*) AS total_orders,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit
FROM sales s
JOIN stores st
    ON s.store_id = st.store_id
WHERE s.order_status = 'Delivered'
GROUP BY st.store_id, st.store_name, st.city
ORDER BY revenue DESC
LIMIT 10;

-- 15. Find stores performing below average revenue

WITH store_sales AS (
    SELECT
        st.store_id,
        st.store_name,
        st.city,
        COALESCE(SUM(s.net_amount), 0) AS revenue
    FROM stores st
    LEFT JOIN sales s
        ON st.store_id = s.store_id
        AND s.order_status = 'Delivered'
    GROUP BY st.store_id, st.store_name, st.city
)
SELECT
    store_id,
    store_name,
    city,
    ROUND(revenue, 2) AS revenue
FROM store_sales
WHERE revenue < (
    SELECT AVG(revenue)
    FROM store_sales
)
ORDER BY revenue;

-- 16. Analyse city-wise store performance

SELECT
    st.city,
    COUNT(DISTINCT st.store_id) AS active_stores,
    COUNT(*) AS total_orders,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit,
    ROUND(AVG(s.delivery_minutes), 2) AS avg_delivery_time
FROM sales s
JOIN stores st
    ON s.store_id = st.store_id
WHERE s.order_status = 'Delivered'
GROUP BY st.city
ORDER BY revenue DESC;

-- 17. Calculate revenue per employee for each store

SELECT
    st.store_id,
    st.store_name,
    st.employee_count,
    ROUND(COALESCE(SUM(s.net_amount), 0), 2) AS revenue,
    ROUND(
        COALESCE(SUM(s.net_amount), 0) /
        NULLIF(st.employee_count, 0), 2
    ) AS revenue_per_employee
FROM stores st
LEFT JOIN sales s
    ON st.store_id = s.store_id
    AND s.order_status = 'Delivered'
GROUP BY
    st.store_id,
    st.store_name,
    st.employee_count
ORDER BY revenue_per_employee DESC;

-- 18. Analyse delivery speed distribution

WITH delivery_analysis AS (
    SELECT
        CASE
            WHEN delivery_minutes <= 10
                THEN 'Very Fast'
            WHEN delivery_minutes <= 20
                THEN 'Fast'
            WHEN delivery_minutes <= 30
                THEN 'Moderate'
            ELSE 'Slow'
        END AS delivery_category
    FROM sales
    WHERE order_status = 'Delivered'
        AND delivery_minutes > 0
)
SELECT
    delivery_category,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) /
        SUM(COUNT(*)) OVER () * 100, 2
    ) AS order_percentage
FROM delivery_analysis
GROUP BY delivery_category;

-- 19. Analyse store-wise cancellation and return rates

SELECT
    st.store_id,
    st.store_name,
    COUNT(*) AS total_orders,

    ROUND(
        SUM(CASE WHEN s.order_status = 'Cancelled'
            THEN 1 ELSE 0 END) /
        COUNT(*) * 100, 2
    ) AS cancellation_rate,

    ROUND(
        SUM(CASE WHEN s.order_status = 'Returned'
            THEN 1 ELSE 0 END) /
        COUNT(*) * 100, 2
    ) AS return_rate

FROM sales s
JOIN stores st
    ON s.store_id = st.store_id
GROUP BY st.store_id, st.store_name
ORDER BY cancellation_rate DESC;

-- 20. Identify peak ordering hours

SELECT
    HOUR(order_date_time) AS order_hour,
    COUNT(*) AS total_orders,
    SUM(
        CASE WHEN order_status = 'Delivered'
        THEN 1 ELSE 0 END
    ) AS delivered_orders
FROM sales
GROUP BY order_hour
ORDER BY order_hour;

-- 21. Rank stores based on monthly revenue

WITH monthly_store_sales AS (
    SELECT
        DATE_FORMAT(s.order_date_time, '%Y-%m') AS month,
        st.store_id,
        st.store_name,
        SUM(s.net_amount) AS revenue
    FROM sales s
    JOIN stores st
        ON s.store_id = st.store_id
    WHERE s.order_status = 'Delivered'
    GROUP BY month, st.store_id, st.store_name
),
ranked_stores AS (
    SELECT *,
        DENSE_RANK() OVER (
            PARTITION BY month
            ORDER BY revenue DESC
        ) AS store_rank
    FROM monthly_store_sales
)
SELECT
    month,
    store_id,
    store_name,
    ROUND(revenue, 2) AS revenue,
    store_rank
FROM ranked_stores
WHERE store_rank <= 5
ORDER BY month, store_rank;

-- 22. Analyse brand-wise profitability

SELECT
    p.brand,
    SUM(s.quantity) AS quantity_sold,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit,
    ROUND(
        SUM(s.order_profit) /
        NULLIF(SUM(s.net_amount), 0) * 100, 2
    ) AS profit_margin
FROM sales s
JOIN products p
    ON s.product_id = p.product_id
WHERE s.order_status = 'Delivered'
GROUP BY p.brand
ORDER BY profit DESC;

-- 23. Identify loss-making products

SELECT
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    ROUND(SUM(s.net_amount), 2) AS revenue,
    ROUND(SUM(s.order_profit), 2) AS profit
FROM sales s
JOIN products p
    ON s.product_id = p.product_id
WHERE s.order_status = 'Delivered'
GROUP BY
    p.product_id,
    p.product_name,
    p.category,
    p.brand
HAVING SUM(s.order_profit) < 0
ORDER BY profit;

-- 24. Compare new and established stores

WITH store_performance AS (
    SELECT
        st.store_id,
        CASE
            WHEN st.opening_year >= 2024
                THEN 'New Store'
            ELSE 'Established Store'
        END AS store_category,
        COALESCE(SUM(s.net_amount), 0) AS revenue,
        COALESCE(SUM(s.order_profit), 0) AS profit
    FROM stores st
    LEFT JOIN sales s
        ON st.store_id = s.store_id
        AND s.order_status = 'Delivered'
    GROUP BY st.store_id, st.opening_year
)
SELECT
    store_category,
    COUNT(*) AS total_stores,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(revenue), 2) AS avg_revenue_per_store,
    ROUND(SUM(profit), 2) AS total_profit
FROM store_performance
GROUP BY store_category;

-- 25. Analyse the impact of financial anomalies

SELECT
    CASE
        WHEN net_amount < 0
            OR operation_charges < 0
            OR discount_amount > gross_amount
            OR discount_amount < 0
        THEN 'Flagged Transactions'
        ELSE 'Normal Transactions'
    END AS transaction_category,

    COUNT(*) AS total_orders,
    ROUND(SUM(net_amount), 2) AS revenue,
    ROUND(SUM(order_profit), 2) AS profit

FROM sales
WHERE order_status = 'Delivered'
GROUP BY transaction_category;