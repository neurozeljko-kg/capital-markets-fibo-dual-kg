MATCH (e:SanctionContagionRisk {graphScope: 'gold'})
RETURN DISTINCT e.id AS entity
ORDER BY entity