MATCH (r:UltimateBeneficialOwnerRole {graphScope: 'gold'})-[:IS_PLAYED_BY]->(p:NaturalPerson {graphScope: 'gold'}),
      (r)-[:IN_CONTEXT_OF]->(t:LegalEntity)
RETURN p.id AS person, t.id AS target
ORDER BY person, target