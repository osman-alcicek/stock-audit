-- Include keys from both sources. Missing quantities must stay NULL.
WITH products AS (
    SELECT sku FROM ledger
    UNION
    SELECT sku FROM counted
)
SELECT p.sku, l.qty AS expected, c.qty AS actual,
       c.qty - l.qty AS delta,
       CASE
           WHEN l.sku IS NULL THEN 'unlisted'
           WHEN c.sku IS NULL THEN 'not_counted'
           WHEN c.qty < l.qty THEN 'shortage'
           ELSE 'surplus'
       END AS status
FROM products AS p
LEFT JOIN ledger AS l ON l.sku = p.sku
LEFT JOIN counted AS c ON c.sku = p.sku
WHERE l.qty IS NOT c.qty
ORDER BY p.sku;
