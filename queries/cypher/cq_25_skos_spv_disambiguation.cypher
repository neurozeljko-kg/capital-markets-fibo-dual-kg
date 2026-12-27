UNWIND ['funding vehicle', 'group parent', 'revolving line', 'orphan spv'] AS searchTerm
MATCH (c:SKOSConcept {graphScope: 'ontology'})
WHERE c.prefLabel_en IS NOT NULL
  AND any(lbl IN (
    [c.prefLabel_en] +
    CASE WHEN c.prefLabel_de IS NULL THEN [] ELSE [c.prefLabel_de] END +
    coalesce(c.altLabels, []) +
    coalesce(c.hiddenLabels, [])
  ) WHERE toLower(lbl) = toLower(searchTerm))
RETURN searchTerm, c.id AS concept, c.notation AS notation, c.prefLabel_en AS prefEn
ORDER BY searchTerm, notation