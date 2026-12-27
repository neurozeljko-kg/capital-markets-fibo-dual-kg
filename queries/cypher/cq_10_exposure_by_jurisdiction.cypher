WITH {EUR: 1.00, USD: 0.92, GBP: 1.17, CHF: 1.06} AS fx
MATCH (f:CreditFacility {graphScope: 'gold'})-[:HAS_BORROWER]->(b:LegalEntity)-[:HAS_JURISDICTION]->(j:SKOSConcept {graphScope: 'ontology'})
WHERE toLower(f.facilityStatus) = 'active'
WITH j.notation AS jurNotation,
     count(DISTINCT f) AS facilityCount,
     round(sum(toFloat(f.principalAmount) * fx[f.currencyCode]) * 100.0) / 100.0 AS totalExposureEur
RETURN jurNotation, facilityCount, totalExposureEur
ORDER BY totalExposureEur DESC, jurNotation