MATCH (e:LegalEntity {graphScope: 'audit_cycles'})-[:HOLDS_EQUITY_IN*1..6 {graphScope: 'audit_cycles'}]->(e)
RETURN DISTINCT e.id AS entity
ORDER BY entity