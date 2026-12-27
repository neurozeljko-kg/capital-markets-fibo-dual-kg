MATCH (f:CreditFacility {graphScope: 'gold'})-[:HAS_BORROWER]->(b:LegalEntity)-[:HAS_JURISDICTION]->(j:SKOSConcept)
WHERE (j)-[:SKOS_BROADER*1..4]->(:SKOSConcept {id: 'Jur_EU'})
RETURN DISTINCT b.id AS borrower, j.notation AS jurNotation
ORDER BY jurNotation, borrower