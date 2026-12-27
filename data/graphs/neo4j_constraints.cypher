// CMKG Neo4j 5 Community Constraints & Indexes
CREATE CONSTRAINT cmkg_node_id IF NOT EXISTS FOR (n:CMKGResource) REQUIRE n.id IS UNIQUE;
CREATE INDEX cmkg_entity_lei IF NOT EXISTS FOR (n:LegalEntity) ON (n.leiValue);
CREATE INDEX cmkg_entity_scope IF NOT EXISTS FOR (n:LegalEntity) ON (n.graphScope);
CREATE INDEX cmkg_facility_id IF NOT EXISTS FOR (n:CreditFacility) ON (n.facilityId);
CREATE INDEX cmkg_facility_scope IF NOT EXISTS FOR (n:CreditFacility) ON (n.graphScope);
CREATE INDEX cmkg_holding_scope IF NOT EXISTS FOR (n:EquityHolding) ON (n.graphScope);
CREATE INDEX cmkg_skos_notation IF NOT EXISTS FOR (n:SKOSConcept) ON (n.notation);
