# Distance (in category edges) from a category up to the root category.

# Placeholders: 'WORD_C'        = category title (namespace 14), e.g. the LCS from FindLCS.sql
#               'ROOT_CATEGORY' = root of the hierarchy, e.g. 'Základné_kategórie' or 'Veda'
# Returns one row with depth = 0 if WORD_C is the root itself, no row if the
# root is not reachable within the depth limit.
WITH RECURSIVE ancestors (category, depth) AS (
#     Start at the category itself (typed from the page row, so longer
#     parent titles are not truncated to the anchor's length)
    SELECT
        start.page_title,
        0
    FROM page AS start
    WHERE start.page_namespace = 14
        AND start.page_title = 'WORD_C'

    UNION

#     Parent categories of the current category
    SELECT
        parent.lt_title,
        child.depth + 1
    FROM ancestors AS child
    JOIN page AS category_page
        ON category_page.page_namespace = 14
        AND category_page.page_title = child.category
        AND category_page.page_is_redirect = 0
    JOIN categorylinks AS cl
        ON cl.cl_from = category_page.page_id
        AND cl.cl_type = 'subcat'
    JOIN linktarget AS parent
        ON parent.lt_id = cl.cl_target_id
        AND parent.lt_namespace = 14
    WHERE child.depth < 20
        AND child.category <> 'ROOT_CATEGORY'
        AND parent.lt_title NOT LIKE '%_ýhonky%'
        AND parent.lt_title NOT LIKE '%_ýhonok%'
        AND parent.lt_title NOT LIKE 'Wikipédia:%'
        AND parent.lt_title NOT LIKE '%Roky%'
        AND parent.lt_title NOT LIKE 'Portál:%'
        AND parent.lt_title NOT LIKE '%_lánky%'
        AND parent.lt_title NOT LIKE '%_tránky%'
        AND parent.lt_title NOT LIKE 'Údržba:%'
        AND parent.lt_title NOT LIKE 'Taxonbary%'
        AND parent.lt_title NOT LIKE 'Webarchive%'
        AND parent.lt_title NOT LIKE 'Pages%'
        AND parent.lt_title NOT LIKE 'Chyby%'
)
SELECT
    CONVERT(category USING utf8mb4) AS category,
    MIN(depth) AS depth
FROM ancestors
WHERE category = 'ROOT_CATEGORY'
GROUP BY category;
