CALL {
  MATCH (p:NaturalPerson {graphScope: 'gold'})<-[:HAS_HOLDER]-(h1:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(t:LegalEntity {graphScope: 'gold'})
  WHERE h1.terminationDate IS NULL
  RETURN p.id AS person, t.id AS target, toFloat(h1.ownershipPercentage) AS pathPct
  UNION ALL
  MATCH (p:NaturalPerson {graphScope: 'gold'})<-[:HAS_HOLDER]-(h1:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(e1:LegalEntity {graphScope: 'gold'})<-[:HAS_HOLDER]-(h2:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(t:LegalEntity {graphScope: 'gold'})
  WHERE e1 <> t AND h1.terminationDate IS NULL AND h2.terminationDate IS NULL
  RETURN p.id AS person, t.id AS target, toFloat(h1.ownershipPercentage) * toFloat(h2.ownershipPercentage) / 100.0 AS pathPct
  UNION ALL
  MATCH (p:NaturalPerson {graphScope: 'gold'})<-[:HAS_HOLDER]-(h1:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(e1:LegalEntity {graphScope: 'gold'})<-[:HAS_HOLDER]-(h2:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(e2:LegalEntity {graphScope: 'gold'})<-[:HAS_HOLDER]-(h3:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(t:LegalEntity {graphScope: 'gold'})
  WHERE e1 <> e2 AND e2 <> t AND e1 <> t
    AND h1.terminationDate IS NULL AND h2.terminationDate IS NULL AND h3.terminationDate IS NULL
  RETURN p.id AS person, t.id AS target,
         toFloat(h1.ownershipPercentage) * toFloat(h2.ownershipPercentage) * toFloat(h3.ownershipPercentage) / 10000.0 AS pathPct
  UNION ALL
  MATCH (p:NaturalPerson {graphScope: 'gold'})<-[:HAS_HOLDER]-(h1:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(e1:LegalEntity {graphScope: 'gold'})<-[:HAS_HOLDER]-(h2:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(e2:LegalEntity {graphScope: 'gold'})<-[:HAS_HOLDER]-(h3:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(e3:LegalEntity {graphScope: 'gold'})<-[:HAS_HOLDER]-(h4:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(t:LegalEntity {graphScope: 'gold'})
  WHERE e1 <> e2 AND e1 <> e3 AND e1 <> t AND e2 <> e3 AND e2 <> t AND e3 <> t
    AND h1.terminationDate IS NULL AND h2.terminationDate IS NULL AND h3.terminationDate IS NULL AND h4.terminationDate IS NULL
  RETURN p.id AS person, t.id AS target,
         toFloat(h1.ownershipPercentage) * toFloat(h2.ownershipPercentage) * toFloat(h3.ownershipPercentage) * toFloat(h4.ownershipPercentage) / 1000000.0 AS pathPct
}
WITH person, target, round(sum(pathPct) * 100.0) / 100.0 AS effectiveStakePct
WHERE effectiveStakePct > 25.0
RETURN person, target, effectiveStakePct
ORDER BY person, target