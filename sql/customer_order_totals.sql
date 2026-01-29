-- Сумма товаров, заказанных по каждому клиенту (наименование клиента, сумма).

SELECT
    c.name AS "Наименование клиента",
    COALESCE(SUM(ol.amount), 0) AS "Сумма"
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
LEFT JOIN order_lines ol ON ol.order_id = o.id
GROUP BY c.id, c.name
ORDER BY "Сумма" DESC;
