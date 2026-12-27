MATCH (f:CreditFacility {graphScope: 'gold'})
WHERE toLower(f.facilityStatus) = 'active'
RETURN f.currencyCode AS currencyCode,
       count(DISTINCT f) AS facilityCount,
       round(sum(toFloat(f.principalAmount)) * 100.0) / 100.0 AS nativeTotal
ORDER BY currencyCode