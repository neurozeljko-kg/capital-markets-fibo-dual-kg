WITH {EUR: 1.00, USD: 0.92, GBP: 1.17, CHF: 1.06} AS fx
MATCH (f:CreditFacility)-[:HAS_BORROWER]->(b:LegalEntity)-[:BELONGS_TO_GROUP]->(g:CorporateGroup)
WHERE f.graphScope IN ['gold', 'audit_cycles']
  AND toLower(f.facilityStatus) = 'active'
WITH g.id AS grp,
     count(DISTINCT f) AS facilityCount,
     round(sum(toFloat(f.principalAmount) * fx[f.currencyCode]) * 100.0) / 100.0 AS totalExposureEur
RETURN grp, facilityCount, totalExposureEur
ORDER BY totalExposureEur DESC, grp