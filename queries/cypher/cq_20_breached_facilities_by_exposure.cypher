WITH {EUR: 1.00, USD: 0.92, GBP: 1.17, CHF: 1.06} AS fx
MATCH (f:BreachedFacility {graphScope: 'gold'})-[:HAS_BORROWER]->(b:LegalEntity)
RETURN f.id AS facility,
       b.id AS borrower,
       round(toFloat(f.principalAmount) * fx[f.currencyCode] * 100.0) / 100.0 AS exposureEur
ORDER BY exposureEur DESC, facility