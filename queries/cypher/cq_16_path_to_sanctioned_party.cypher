CALL {
  MATCH (f:CreditFacility {graphScope: 'gold'})-[:HAS_BORROWER]->(b:LegalEntity),
        (f)-[:HAS_GUARANTOR]->(s:CMKGResource {graphScope: 'gold', isSanctioned: true})
  RETURN f.id AS facility, b.id AS borrower, s.id AS sanctioned, 'direct_guarantor' AS vector
  UNION
  MATCH (f:CreditFacility {graphScope: 'gold'})-[:HAS_BORROWER]->(b:LegalEntity),
        (f)-[:HAS_GUARANTOR]->(mid:LegalEntity),
        (s:CMKGResource {graphScope: 'gold', isSanctioned: true})-[:HOLDS_EQUITY_IN]->(mid)
  RETURN f.id AS facility, b.id AS borrower, s.id AS sanctioned, 'guarantor_owner' AS vector
}
RETURN DISTINCT facility, borrower, sanctioned, vector
ORDER BY facility, sanctioned, vector