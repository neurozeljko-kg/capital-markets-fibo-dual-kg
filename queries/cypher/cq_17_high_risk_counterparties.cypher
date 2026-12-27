MATCH (e:HighRiskCounterparty {graphScope: 'gold'})
RETURN DISTINCT e.id AS entity,
       (e:SanctionContagionRisk) AS hasSanctionRisk,
       EXISTS { MATCH (e)-[:HAS_FACILITY]->(:BreachedFacility {graphScope: 'gold'}) } AS hasBreachedFacility
ORDER BY entity