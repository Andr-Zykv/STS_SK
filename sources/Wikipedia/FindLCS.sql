# Least common subsumer(s) of two Wikipedia articles in the category graph.

# Placeholders: 'WORD_A', 'WORD_B' = article titles (namespace 0, e.g. 'Pes_domáci').
# Returns every common ancestor category, nearest first (by depth_a + depth_b),
# where depth_x = shortest number of category edges from article x up to that
# category (direct category = 1). The first row is the LCS; later rows matter
# because the nearest one may not be connected to the root (e.g. the animal
# taxonomy 'Mäsožravce' -> ... -> 'Živorodé' dead-ends below any content root).
WITH RECURSIVE ancestors (word, category, depth) AS (
#     Categories directly assigned to either article
    SELECT
        article.page_title,
        lt.lt_title,
        1
    FROM page AS article
    JOIN categorylinks AS cl
        ON cl.cl_from = article.page_id
        AND cl.cl_type = 'page'
    JOIN linktarget AS lt
        ON lt.lt_id = cl.cl_target_id
        AND lt.lt_namespace = 14
    WHERE article.page_namespace = 0
        AND article.page_is_redirect = 0
        AND article.page_title IN ('WORD_A', 'WORD_B')
        AND lt.lt_title NOT LIKE '%_ýhonky%'
        AND lt.lt_title NOT LIKE '%_ýhonok%'
        AND lt.lt_title NOT LIKE 'Wikipédia:%'
        AND lt.lt_title NOT LIKE '%Roky%'
        AND lt.lt_title NOT LIKE 'Portál:%'
        AND lt.lt_title NOT LIKE '%_lánky%'
        AND lt.lt_title NOT LIKE '%_tránky%'
        AND lt.lt_title NOT LIKE 'Údržba:%'
        AND lt.lt_title NOT LIKE 'Taxonbary%'
        AND lt.lt_title NOT LIKE 'Webarchive%'
        AND lt.lt_title NOT LIKE 'Pages%'
        AND lt.lt_title NOT LIKE 'Chyby%'

    UNION

#     Parent categories of the current category
    SELECT
        child.word,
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
    WHERE child.depth < 30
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
),
shortest AS (
    -- Shortest distance from each article to each of its ancestors
    SELECT
        word,
        category,
        MIN(depth) AS depth
    FROM ancestors
    GROUP BY word, category
),
common AS (
    SELECT
        a.category,
        a.depth AS depth_a,
        b.depth AS depth_b
    FROM shortest AS a
    JOIN shortest AS b
        ON b.category = a.category
    WHERE a.word = 'WORD_A'
        AND b.word = 'WORD_B'
)
SELECT
    CONVERT(category USING utf8mb4) AS category,
    depth_a,
    depth_b,
    (depth_a + depth_b) / 2 AS av_depth
FROM common
ORDER BY depth_a + depth_b, category;
