MATCH (e:LegalEntity)-[rel:HAS_MDM_CONFLICT]->(c:MDMConflictRecord)
WHERE rel.graphScope IN ['gold', 'audit_cycles']
RETURN c.id AS conflict,
       e.id AS entity,
       c.conflictAttribute AS attrName,
       c.winningValue AS winningVal,
       c.overriddenValue AS overriddenVal,
       c.sourceSystem AS overriddenSource
ORDER BY conflict