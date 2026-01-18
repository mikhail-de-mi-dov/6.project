SELECT 
    c.name AS client_name,
    COALESCE(SUM(o.total_amount), 0) AS total_sum
FROM clients c
LEFT JOIN orders o ON c.id = o.client_id AND o.status != 'cancelled'
GROUP BY c.id, c.name
ORDER BY total_sum DESC, c.name;

SELECT 
    parent.id AS category_id,
    parent.name AS category_name,
    COUNT(DISTINCT child.id) AS first_level_children_count
FROM categories parent
LEFT JOIN category_closure cc ON parent.id = cc.ancestor_id
LEFT JOIN categories child ON cc.descendant_id = child.id AND cc.depth = 1
GROUP BY parent.id, parent.name
ORDER BY parent.name;


CREATE OR REPLACE VIEW top_5_products_last_month AS
WITH monthly_sales AS (
    SELECT 
        n.id AS nomenclature_id,
        n.name AS product_name,
        SUM(oi.quantity) AS total_sold_quantity,
        (
            SELECT c1.name
            FROM nomenclature_categories nc
            JOIN category_closure cc ON cc.descendant_id = nc.category_id
            JOIN categories c1 ON cc.ancestor_id = c1.id
            WHERE nc.nomenclature_id = n.id
              AND nc.is_primary = TRUE
              AND c1.level = 1
            ORDER BY cc.depth ASC, c1.name ASC
            LIMIT 1
        ) AS first_level_category
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.id
    JOIN nomenclature n ON oi.nomenclature_id = n.id
    WHERE o.order_date >= CURRENT_DATE - INTERVAL '30 days'
      AND o.order_date <= CURRENT_DATE
      AND o.status != 'cancelled'
    GROUP BY n.id, n.name
)
SELECT 
    product_name AS "Наименование товара",
    COALESCE(first_level_category, 'Без категории') AS "Категория 1-го уровня",
    total_sold_quantity AS "Общее количество проданных штук"
FROM monthly_sales
ORDER BY total_sold_quantity DESC
LIMIT 5;

DROP MATERIALIZED VIEW IF EXISTS top_5_products_last_month_materialized;
CREATE MATERIALIZED VIEW top_5_products_last_month_materialized AS
SELECT 
    n.name AS product_name,
    COALESCE(
        (SELECT c1.name
         FROM nomenclature_categories nc
         JOIN category_closure cc ON cc.descendant_id = nc.category_id
         JOIN categories c1 ON cc.ancestor_id = c1.id
         WHERE nc.nomenclature_id = n.id
           AND nc.is_primary = TRUE
           AND c1.level = 1
         ORDER BY cc.depth ASC, c1.name ASC
         LIMIT 1),
        'Без категории'
    ) AS first_level_category,
    SUM(oi.quantity) AS total_sold_quantity
FROM order_items oi
JOIN orders o ON oi.order_id = o.id
JOIN nomenclature n ON oi.nomenclature_id = n.id
WHERE o.order_date >= CURRENT_DATE - INTERVAL '30 days'
  AND o.order_date <= CURRENT_DATE
  AND o.status != 'cancelled'
GROUP BY n.id, n.name
ORDER BY total_sold_quantity DESC
LIMIT 5;

CREATE UNIQUE INDEX idx_top5_monthly ON top_5_products_last_month_materialized (product_name, first_level_category);

CREATE OR REPLACE FUNCTION refresh_top_5_products_last_month()
RETURNS void AS $$
BEGIN
    REFRESH MATERIALIZED VIEW CONCURRENTLY top_5_products_last_month_materialized;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE VIEW top_5_products_last_month_optimized AS
SELECT 
    n.name AS "Наименование товара",
    COALESCE(
        (SELECT c1.name
         FROM nomenclature_categories nc
         JOIN category_closure cc ON cc.descendant_id = nc.category_id
         JOIN categories c1 ON cc.ancestor_id = c1.id
         WHERE nc.nomenclature_id = n.id
           AND nc.is_primary = TRUE
           AND c1.level = 1
         ORDER BY cc.depth ASC
         LIMIT 1),
        'Без категории'
    ) AS "Категория 1-го уровня",
    SUM(oi.quantity) AS "Общее количество проданных штук"
FROM order_items oi
JOIN orders o ON oi.order_id = o.id
JOIN nomenclature n ON oi.nomenclature_id = n.id
WHERE o.order_date >= CURRENT_DATE - INTERVAL '30 days'
  AND o.order_date <= CURRENT_DATE
  AND o.status != 'cancelled'
GROUP BY n.id, n.name
ORDER BY SUM(oi.quantity) DESC
LIMIT 5;

CREATE INDEX IF NOT EXISTS idx_orders_date_status ON orders(order_date, status) WHERE status != 'cancelled';

CREATE INDEX IF NOT EXISTS idx_orders_date_range ON orders(order_date);
