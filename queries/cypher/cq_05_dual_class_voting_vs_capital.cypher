MATCH (h:EquityHolding {graphScope: 'gold'})-[:HAS_HOLDER]->(holder:CMKGResource),
      (h)-[:HOLDS_SHARE_IN]->(target:LegalEntity)
WHERE toFloat(h.votingRightsPercentage) <> toFloat(h.ownershipPercentage)
RETURN h.id AS holding,
       holder.id AS holder,
       target.id AS target,
       toFloat(h.ownershipPercentage) AS ownershipPct,
       toFloat(h.votingRightsPercentage) AS votingPct,
       h.shareClass AS shareClass
ORDER BY holding