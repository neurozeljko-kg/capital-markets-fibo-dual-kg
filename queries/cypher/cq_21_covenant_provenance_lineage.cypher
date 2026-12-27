MATCH (c:BreachedCovenant {graphScope: 'gold'})-[:APPLIES_TO_FACILITY]->(f:CreditFacility {graphScope: 'gold'})
RETURN c.id AS covenant,
       f.id AS facility,
       c.wasDerivedFrom AS docURI,
       c.sourceCharStart AS charStart,
       c.sourceCharEnd AS charEnd,
       c.extractionConfidence AS confidence,
       c.sourceExcerpt AS excerpt
ORDER BY covenant