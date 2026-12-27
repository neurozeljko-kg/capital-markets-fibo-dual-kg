MATCH (p:NaturalPerson {id: 'Person_NP_01', graphScope: 'gold'})<-[:HAS_HOLDER]-(h1:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(l1:LegalEntity),
      (l1)<-[:HAS_HOLDER]-(h2:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(l2:LegalEntity),
      (l2)<-[:HAS_HOLDER]-(h3:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(l3:LegalEntity),
      (l3)<-[:HAS_HOLDER]-(h4:EquityHolding {graphScope: 'gold'})-[:HOLDS_SHARE_IN]->(t:LegalEntity {id: 'Entity_LE_04', graphScope: 'gold'})
WHERE l1 <> l2 AND l2 <> l3 AND l3 <> t
RETURN p.id AS person,
       p.formalName AS personName,
       l1.id AS l1,
       l2.id AS l2,
       l3.id AS l3,
       t.id AS target,
       t.legalName AS targetName,
       round(
         toFloat(h1.ownershipPercentage)
         * toFloat(h2.ownershipPercentage)
         * toFloat(h3.ownershipPercentage)
         * toFloat(h4.ownershipPercentage)
         / 10000.0
       ) / 100.0 AS effectivePct