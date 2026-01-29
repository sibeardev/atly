-- Количество дочерних элементов первого уровня вложенности для категории номенклатуры.

SELECT
    c.name AS "Категория",
    COUNT(child.id) AS "Количество дочерних"
FROM categories c
LEFT JOIN categories child ON child.parent_id = c.id
GROUP BY c.id, c.name
ORDER BY c.parent_id NULLS FIRST, c.name;
