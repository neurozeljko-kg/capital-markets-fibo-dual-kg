-- Capital Markets FIBO Dual-KG — Authoritative Relational Schema (6 Tables)
-- ANSI SQL compatible with DuckDB, PostgreSQL, SQLite, and Databricks SQL.

CREATE TABLE IF NOT EXISTS corporate_groups (
    group_id        VARCHAR(32) PRIMARY KEY,
    group_name      VARCHAR(160) NOT NULL,
    headquarters_cc VARCHAR(8) NOT NULL,
    source_system   VARCHAR(64) NOT NULL,
    updated_at      TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS legal_entities (
    entity_id           VARCHAR(32) PRIMARY KEY,
    legal_name          VARCHAR(200) NOT NULL,
    lei                 VARCHAR(32) NOT NULL,
    bic                 VARCHAR(16),
    jurisdiction_code   VARCHAR(8) NOT NULL,
    entity_type_code    VARCHAR(32) NOT NULL,
    entity_status_code  VARCHAR(32) NOT NULL,
    group_id            VARCHAR(32),
    is_sanctioned       BOOLEAN NOT NULL DEFAULT FALSE,
    source_system       VARCHAR(64) NOT NULL,
    updated_at          TIMESTAMP NOT NULL,
    FOREIGN KEY (group_id) REFERENCES corporate_groups(group_id)
);

CREATE TABLE IF NOT EXISTS natural_persons (
    person_id           VARCHAR(32) PRIMARY KEY,
    full_name           VARCHAR(160) NOT NULL,
    nationality_code    VARCHAR(8) NOT NULL,
    is_sanctioned       BOOLEAN NOT NULL DEFAULT FALSE,
    source_system       VARCHAR(64) NOT NULL,
    updated_at          TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS equity_holdings (
    holding_id          VARCHAR(32) PRIMARY KEY,
    holder_id           VARCHAR(32) NOT NULL,
    holder_type         VARCHAR(24) NOT NULL,  -- 'LEGAL_ENTITY' or 'NATURAL_PERSON'
    target_entity_id    VARCHAR(32) NOT NULL,
    ownership_pct       DECIMAL(7, 4) NOT NULL,
    voting_rights_pct   DECIMAL(7, 4) NOT NULL,
    share_class         VARCHAR(48) NOT NULL,
    effective_date      DATE NOT NULL,
    termination_date    DATE,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    source_system       VARCHAR(64) NOT NULL,
    FOREIGN KEY (target_entity_id) REFERENCES legal_entities(entity_id)
);

CREATE TABLE IF NOT EXISTS credit_facilities (
    facility_id          VARCHAR(32) PRIMARY KEY,
    facility_name        VARCHAR(200) NOT NULL,
    borrower_id          VARCHAR(32) NOT NULL,
    lender_id            VARCHAR(32) NOT NULL,
    guarantor_id         VARCHAR(32),
    guarantor_type       VARCHAR(24),  -- 'LEGAL_ENTITY' or 'NATURAL_PERSON'
    instrument_type_code VARCHAR(32) NOT NULL,
    currency_code        VARCHAR(8) NOT NULL,
    principal_amount     DECIMAL(16, 2) NOT NULL,
    facility_status      VARCHAR(32) NOT NULL,
    effective_date       DATE NOT NULL,
    maturity_date        DATE NOT NULL,
    source_system        VARCHAR(64) NOT NULL,
    updated_at           TIMESTAMP NOT NULL,
    FOREIGN KEY (borrower_id) REFERENCES legal_entities(entity_id),
    FOREIGN KEY (lender_id) REFERENCES legal_entities(entity_id)
);

CREATE TABLE IF NOT EXISTS collaterals (
    collateral_id       VARCHAR(32) PRIMARY KEY,
    facility_id         VARCHAR(32) NOT NULL,
    collateral_type     VARCHAR(64) NOT NULL,
    currency_code       VARCHAR(8) NOT NULL,
    collateral_value    DECIMAL(16, 2) NOT NULL,
    pledgor_id          VARCHAR(32) NOT NULL,
    source_system       VARCHAR(64) NOT NULL,
    FOREIGN KEY (facility_id) REFERENCES credit_facilities(facility_id),
    FOREIGN KEY (pledgor_id) REFERENCES legal_entities(entity_id)
);