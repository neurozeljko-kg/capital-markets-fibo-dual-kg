MATCH (f:CreditFacility {graphScope: 'gold'})
OPTIONAL MATCH (f)-[:IS_COLLATERALIZED_BY]->(c:Collateral {graphScope: 'gold'})
WITH f.id AS facility,
     toFloat(f.principalAmount) AS principalAmt,
     coalesce(toFloat(c.collateralValue), 0.0) AS collateralTotal
RETURN facility,
       principalAmt,
       collateralTotal,
       round((collateralTotal / principalAmt) * 10000.0) / 100.0 AS coveragePct
ORDER BY facility