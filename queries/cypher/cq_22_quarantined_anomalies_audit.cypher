CALL {
  MATCH (r:LegalEntity {graphScope: 'quarantine'})
  RETURN r.id AS resource, 'LegalEntity' AS rdfType
  UNION
  MATCH (r:CreditFacility {graphScope: 'quarantine'})
  RETURN r.id AS resource, 'CreditFacility' AS rdfType
}
RETURN resource, rdfType
ORDER BY rdfType, resource