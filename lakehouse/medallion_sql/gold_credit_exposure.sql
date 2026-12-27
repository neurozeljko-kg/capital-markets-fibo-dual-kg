-- Medallion Gold Layer (DuckDB / Databricks ANSI SQL)
-- Aggregates active credit exposure and collateral coverage per Corporate Group
-- to cross-verify against SPARQL and Neo4j Cypher CQ-07..CQ-12 queries.

CREATE OR REPLACE VIEW gold_group_credit_exposure AS
WITH fx_rates AS (
    SELECT 'EUR' AS currency_code, 1.00 AS eur_rate
    UNION ALL SELECT 'USD', 0.92
    UNION ALL SELECT 'GBP', 1.17
    UNION ALL SELECT 'CHF', 1.06
),
facility_collateral AS (
    SELECT
        facility_id,
        SUM(collateral_value) AS total_collateral_native
    FROM bronze_collaterals
    GROUP BY facility_id
)
SELECT
    g.group_id,
    g.group_name,
    COUNT(DISTINCT f.facility_id) AS active_facility_count,
    ROUND(SUM(f.principal_amount * fx.eur_rate), 2) AS total_exposure_eur,
    ROUND(SUM(COALESCE(c.total_collateral_native, 0.0) * fx.eur_rate), 2) AS total_collateral_eur,
    ROUND(
        100.0 * SUM(COALESCE(c.total_collateral_native, 0.0) * fx.eur_rate)
        / NULLIF(SUM(f.principal_amount * fx.eur_rate), 0.0),
        2
    ) AS collateral_coverage_pct
FROM silver_credit_facilities_clean f
JOIN silver_legal_entities_clean e
    ON f.borrower_id = e.entity_id
JOIN bronze_corporate_groups g
    ON e.group_id = g.group_id
JOIN fx_rates fx
    ON f.currency_code = fx.currency_code
LEFT JOIN facility_collateral c
    ON f.facility_id = c.facility_id
WHERE f.facility_status = 'Active'
GROUP BY g.group_id, g.group_name
ORDER BY total_exposure_eur DESC;