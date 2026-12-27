MATCH (c:FinancialCovenant)-[:APPLIES_TO_FACILITY]->(f:CreditFacility)
WHERE c.graphScope IN ['gold', 'audit_cycles']
RETURN c.id AS covenant,
       f.id AS facility,
       c.metricName AS metric,
       c.thresholdOperator AS op,
       toFloat(c.thresholdValue) AS threshold,
       toFloat(c.observedValue) AS observed,
       c.isBreached AS isBreached
ORDER BY covenant