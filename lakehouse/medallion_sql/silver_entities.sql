-- Medallion Silver Layer (DuckDB / Databricks ANSI SQL)
-- Normalizes Bronze legal entities, flags ISO 17442 LEI violations,
-- identifies >100% oversubscribed targets and dissolved borrowers,
-- and splits Clean Silver tables from Quarantined anomalies.

CREATE OR REPLACE VIEW silver_entity_quality_audit AS
WITH active_ownership_sums AS (
    SELECT
        target_entity_id,
        SUM(ownership_pct) AS total_active_ownership_pct
    FROM bronze_equity_holdings
    WHERE is_active = TRUE
    GROUP BY target_entity_id
)
SELECT
    e.entity_id,
    TRIM(e.legal_name) AS legal_name,
    UPPER(TRIM(e.lei)) AS lei,
    UPPER(TRIM(e.bic)) AS bic,
    UPPER(TRIM(e.jurisdiction_code)) AS jurisdiction_code,
    UPPER(TRIM(e.entity_type_code)) AS entity_type_code,
    UPPER(TRIM(e.entity_status_code)) AS entity_status_code,
    e.group_id,
    e.is_sanctioned,
    e.source_system,
    e.updated_at,
    COALESCE(o.total_active_ownership_pct, 0.0) AS total_active_ownership_pct,
    REGEXP_MATCHES(UPPER(TRIM(e.lei)), '^[0-9A-Z]{18}[0-9]{2}$') AS lei_valid,
    CASE
        WHEN NOT REGEXP_MATCHES(UPPER(TRIM(e.lei)), '^[0-9A-Z]{18}[0-9]{2}$') THEN 'QUARANTINE_FIN02_INVALID_LEI'
        WHEN COALESCE(o.total_active_ownership_pct, 0.0) > 100.0 THEN 'QUARANTINE_FIN01_OWNERSHIP_OVER_100'
        ELSE 'SILVER_CLEAN'
    END AS quality_gate_status
FROM bronze_legal_entities e
LEFT JOIN active_ownership_sums o
    ON e.entity_id = o.target_entity_id;

CREATE OR REPLACE VIEW silver_legal_entities_clean AS
SELECT
    entity_id, legal_name, lei, bic, jurisdiction_code,
    entity_type_code, entity_status_code, group_id,
    is_sanctioned, source_system, updated_at
FROM silver_entity_quality_audit
WHERE quality_gate_status = 'SILVER_CLEAN';

CREATE OR REPLACE VIEW silver_legal_entities_quarantine AS
SELECT *
FROM silver_entity_quality_audit
WHERE quality_gate_status <> 'SILVER_CLEAN';

CREATE OR REPLACE VIEW silver_facilities_audit AS
SELECT
    f.*,
    e.entity_status_code AS borrower_status,
    CASE
        WHEN UPPER(f.facility_status) = 'ACTIVE' AND UPPER(e.entity_status_code) = 'DISSOLVED'
            THEN 'QUARANTINE_FIN04_DISSOLVED_BORROWER'
        WHEN NOT (f.currency_code IN ('EUR', 'USD', 'GBP', 'CHF'))
            THEN 'QUARANTINE_FIN05_INVALID_CURRENCY'
        ELSE 'SILVER_CLEAN'
    END AS quality_gate_status
FROM bronze_credit_facilities f
JOIN bronze_legal_entities e
    ON f.borrower_id = e.entity_id;

CREATE OR REPLACE VIEW silver_credit_facilities_clean AS
SELECT
    facility_id, facility_name, borrower_id, lender_id, guarantor_id,
    guarantor_type, instrument_type_code, currency_code, principal_amount,
    facility_status, effective_date, maturity_date, source_system, updated_at
FROM silver_facilities_audit
WHERE quality_gate_status = 'SILVER_CLEAN';

CREATE OR REPLACE VIEW silver_credit_facilities_quarantine AS
SELECT *
FROM silver_facilities_audit
WHERE quality_gate_status <> 'SILVER_CLEAN';

CREATE OR REPLACE VIEW silver_equity_holdings_clean AS
SELECT h.*
FROM bronze_equity_holdings h
JOIN silver_legal_entities_clean e
    ON h.target_entity_id = e.entity_id;