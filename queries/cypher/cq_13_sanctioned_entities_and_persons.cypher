MATCH (p:CMKGResource {graphScope: 'gold', isSanctioned: true})
RETURN DISTINCT p.id AS party
ORDER BY party