MATCH (s:CMKGResource)-[r:SAME_AS]->(o:CMKGResource)
WHERE r.graphScope IN ['gold', 'audit_cycles']
RETURN s.id AS s, o.id AS o