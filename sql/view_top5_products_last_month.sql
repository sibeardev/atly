-- Отчёт (view): Топ-5 самых покупаемых товаров за последний месяц по количеству штук.
-- Колонки: Наименование товара, Категория 1-го уровня, Общее количество проданных штук.

DROP VIEW IF EXISTS view_top5_products_last_month;

CREATE VIEW view_top5_products_last_month AS
WITH RECURSIVE
tree AS (

    SELECT
        id,
        name,
        parent_id,
        0 AS depth,
        name AS level0_name
    FROM categories
    WHERE parent_id IS NULL

    UNION ALL

    SELECT
        c.id,
        c.name,
        c.parent_id,
        t.depth + 1,
        CASE WHEN t.depth = 0 THEN t.name ELSE t.level0_name END
    FROM categories c
    JOIN tree t ON c.parent_id = t.id
),
last_month_lines AS (
    SELECT
        ol.nomenclature_id,
        ol.quantity
    FROM order_lines ol
    JOIN orders o ON o.id = ol.order_id
    WHERE o.created_at >= date_trunc('month', CURRENT_DATE - interval '1 month')
      AND o.created_at < date_trunc('month', CURRENT_DATE)
),
totals AS (
    SELECT
        nomenclature_id,
        SUM(quantity) AS total_qty
    FROM last_month_lines
    GROUP BY nomenclature_id
)
SELECT
    n.name AS "Наименование товара",
    COALESCE(t.level0_name, '(корень)') AS "Категория 1-го уровня",
    tot.total_qty AS "Общее количество проданных штук"
FROM totals tot
JOIN nomenclature n ON n.id = tot.nomenclature_id
LEFT JOIN tree t ON t.id = n.category_id
ORDER BY tot.total_qty DESC
LIMIT 5;
