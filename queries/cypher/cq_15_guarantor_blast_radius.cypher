WITH {EUR: 1.00, USD: 0.92, GBP: 1.17, CHF: 1.06} AS fx
MATCH (f:CreditFacility {graphScope: 'gold'})-[:HAS_GUARANTOR]->(g:CMKGResource)
WHERE toLower(f.facilityStatus) = 'active'
WITH g.id AS guarantor,
     count(DISTINCT f) AS guaranteedFacilities,
     round(sum(toFloat(f.principalAmount) * fx[f.currencyCode]) * 100.0) / 100.0 AS blastRadiusEur
RETURN guarantor, guaranteedFacilities, blastRadiusEur
ORDER BY blastRadiusEur DESC, guarantor