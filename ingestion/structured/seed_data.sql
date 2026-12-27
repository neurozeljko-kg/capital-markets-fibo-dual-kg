-- Capital Markets FIBO Dual-KG — Authoritative Seed Dataset
-- Embedded scenarios:
--   1. 4-layer UBO chain across 4 jurisdictions (CH -> LU -> IE -> DE):
--      NP_01 -> LE_01 (80%) -> LE_02 (80%) -> LE_03 (62.5%) -> LE_04 (78.5%) = 31.40% exact!
--   2. Dual-class voting vs capital discrepancy on LE_11 (NP_03: 60% capital / 75% voting).
--   3. SPV borrower (LE_09) with sanctioned guarantor (LE_10, owned 100% by sanctioned NP_09).
--   4. Hidden 3-entity circular ownership cycle: LE_21 -> LE_22 -> LE_23 -> LE_21.
--   5. Bronze data-quality traps quarantined in Silver/Gold:
--      - LE_24 active ownership sum = 112.0% (FIN-01)
--      - LE_25 invalid LEI 'INVALID-LEI-999' (FIN-02)
--      - FAC_15 active facility on Dissolved LE_25 (FIN-04)

INSERT INTO corporate_groups VALUES
('GRP_01', 'RheinWerk Industrial Group', 'CH', 'GLEIF', '2026-12-20 08:00:00'),
('GRP_02', 'NordStern Logistics Group',  'DE', 'GLEIF', '2026-12-20 08:00:00'),
('GRP_03', 'Alpine BioEnergy Group',     'CH', 'GLEIF', '2026-12-20 08:00:00'),
('GRP_04', 'Meridian Maritime Group',    'UK', 'GLEIF', '2026-12-20 08:00:00'),
('GRP_05', 'Cygnus Structured Group',    'UK', 'GLEIF', '2026-12-20 08:00:00');

INSERT INTO legal_entities VALUES
-- Group 1: 4-Layer UBO Chain (CH -> LU -> IE -> DE)
('LE_01', 'Helvetia Private HoldCo AG',         '549300HELVETIA000101', 'HELVCHZZ', 'CH', 'HOLDCO', 'ACTIVE',    'GRP_01', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_02', 'LuxBridge Intermediate S.a r.l.',    '549300LUXBRIDG000202', 'LUXBLULL', 'LU', 'HOLDCO', 'ACTIVE',    'GRP_01', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_03', 'Emerald Isle Capital DAC',           '549300EMERALDC000303', 'EMERIED2', 'IE', 'SPV',    'ACTIVE',    'GRP_01', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_04', 'RheinWerk Industrial GmbH',          '529900RHEINWRK000404', 'RHEIDEFF', 'DE', 'OPCO',   'ACTIVE',    'GRP_01', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
-- Syndicate Banks (Lenders)
('LE_05', 'EuroClear Commercial Bank AG',       '529900EUROCLBK000505', 'ECLBDEFF', 'DE', 'BANK',   'ACTIVE',    NULL,     FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_06', 'Zurich Merchant Bank AG',            '549300ZURICHMB000606', 'ZMBKCHZZ', 'CH', 'BANK',   'ACTIVE',    NULL,     FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
-- Group 2: NordStern + SPV with Sanctioned Guarantor (LE_10)
('LE_07', 'NordStern Logistics Holding AG',     '529900NORDSTRN000707', 'NSTLDEHH', 'DE', 'HOLDCO', 'ACTIVE',    'GRP_02', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_08', 'NordStern Freight Operations GmbH',  '529900NORDOPCO000808', 'NSOPDEHH', 'DE', 'OPCO',   'ACTIVE',    'GRP_02', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_09', 'NordStern Funding SPV I S.a r.l.',   '549300NORDSPV1000909', 'NSSPLULL', 'LU', 'SPV',    'ACTIVE',    'GRP_02', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_10', 'Volga Trade Guarantee Holdings Ltd', '549300VOLGAGUA001010', 'VOLGGB2L', 'UK', 'HOLDCO', 'ACTIVE',    'GRP_02', TRUE,  'GLEIF',       '2026-12-20 09:00:00'),
-- Group 3: Alpine BioEnergy (Dual-Class Voting & Breached Covenant Target)
('LE_11', 'Alpine BioEnergy Holding AG',        '549300ALPINEHD001111', 'ALPBCHZZ', 'CH', 'HOLDCO', 'ACTIVE',    'GRP_03', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_12', 'Alpine BioFuels Deutschland GmbH',   '529900ALPINEBF001212', 'ALBFDEMM', 'DE', 'OPCO',   'ACTIVE',    'GRP_03', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_13', 'Alpine Green Bond SPV DAC',          '549300ALPINESP001313', 'ALGPIED2', 'IE', 'SPV',    'ACTIVE',    'GRP_03', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_14', 'Alpine Renewables UK Ltd',           '549300ALPINEUK001414', 'ALUKGB2L', 'UK', 'OPCO',   'ACTIVE',    'GRP_03', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
-- Group 4: Meridian Maritime (Multi-Currency & Breached Covenant Target)
('LE_15', 'Meridian Maritime Holdings PLC',     '549300MERIDIAN001515', 'MERIGB2L', 'UK', 'HOLDCO', 'ACTIVE',    'GRP_04', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_16', 'Meridian Container Lines GmbH',      '529900MERIDCON001616', 'MCOLDEHH', 'DE', 'OPCO',   'ACTIVE',    'GRP_04', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_17', 'Meridian Fleet Leasing S.a r.l.',    '549300MERIDFLE001717', 'MFLELULL', 'LU', 'SPV',    'ACTIVE',    'GRP_04', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_18', 'Meridian Americas Terminal Corp',    '549300MERIDUSA001818', 'MUSAUS33', 'US', 'OPCO',   'ACTIVE',    'GRP_04', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
-- Institutional Funds
('LE_19', 'Sovereign Infra Fund SCSp',          '549300SOVINFRA001919', 'SOVILULL', 'LU', 'FUND',   'ACTIVE',    NULL,     FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_20', 'Atlantic Credit Partners LP',        '549300ATLANTIC002020', 'ATCPUS33', 'US', 'FUND',   'ACTIVE',    NULL,     FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
-- Group 5: Hidden 3-Entity Circular Ownership Cycle (LE_21 -> LE_22 -> LE_23 -> LE_21)
('LE_21', 'Cygnus Offshore Holdings Ltd',       '549300CYGNUSOF002121', 'CYGNGB2L', 'UK', 'HOLDCO', 'ACTIVE',    'GRP_05', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_22', 'Vega Structured Finance S.a r.l.',   '549300VEGASTRU002222', 'VEGALULL', 'LU', 'SPV',    'ACTIVE',    'GRP_05', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
('LE_23', 'Orion Asset Management AG',          '549300ORIONASM002323', 'ORIOCHZZ', 'CH', 'HOLDCO', 'ACTIVE',    'GRP_05', FALSE, 'GLEIF',       '2026-12-20 09:00:00'),
-- Bronze Data-Quality Trap Entities (Quarantined in Silver/Gold)
('LE_24', 'OverSubscribed Ventures GmbH',       '529900OVERSUBS002424', 'OVSVDEFF', 'DE', 'OPCO',   'ACTIVE',    'GRP_01', FALSE, 'CoreBanking', '2026-12-20 09:00:00'),
('LE_25', 'Dormant Shell Trading Ltd',          'INVALID-LEI-999',      'DORMGB2L', 'UK', 'SPV',    'DISSOLVED', 'GRP_05', FALSE, 'CoreBanking', '2026-12-20 09:00:00');

INSERT INTO natural_persons VALUES
('NP_01', 'Dr. Heinrich Vogel', 'CH', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_02', 'Elena Rossi',        'DE', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_03', 'Markus Weber',       'CH', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_04', 'Claire Dubois',      'LU', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_05', 'Arthur Pendelton',   'UK', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_06', 'Sofia Lindqvist',    'DE', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_07', 'Lukas Meyer',        'CH', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_08', 'Hannah Kowalski',    'DE', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_09', 'Viktor Morozov',     'UK', TRUE,  'OFAC_EU_List', '2026-12-20 09:00:00'),
('NP_10', 'David Sterling',     'US', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_11', 'Nadia Benali',       'LU', FALSE, 'KYC_Registry', '2026-12-20 09:00:00'),
('NP_12', 'Thomas Richter',     'DE', FALSE, 'KYC_Registry', '2026-12-20 09:00:00');

INSERT INTO equity_holdings VALUES
-- Group 1: 4-Layer UBO Chain (NP_01 effective stake in LE_04 = 0.80 * 0.80 * 0.625 * 0.785 = 31.40%)
('EH_01', 'NP_01', 'NATURAL_PERSON', 'LE_01',  80.0000,  80.0000, 'Common_A',   '2021-01-15', NULL, TRUE, 'GLEIF'),
('EH_02', 'NP_06', 'NATURAL_PERSON', 'LE_01',  20.0000,  20.0000, 'Common_A',   '2021-01-15', NULL, TRUE, 'GLEIF'),
('EH_03', 'LE_01', 'LEGAL_ENTITY',   'LE_02',  80.0000,  80.0000, 'Ordinary',   '2021-03-01', NULL, TRUE, 'GLEIF'),
('EH_04', 'NP_07', 'NATURAL_PERSON', 'LE_02',  20.0000,  20.0000, 'Ordinary',   '2021-03-01', NULL, TRUE, 'GLEIF'),
('EH_05', 'LE_02', 'LEGAL_ENTITY',   'LE_03',  62.5000,  62.5000, 'Preference', '2022-01-10', NULL, TRUE, 'GLEIF'),
('EH_06', 'NP_08', 'NATURAL_PERSON', 'LE_03',  37.5000,  37.5000, 'Ordinary',   '2022-01-10', NULL, TRUE, 'GLEIF'),
('EH_07', 'LE_03', 'LEGAL_ENTITY',   'LE_04',  78.5000,  78.5000, 'Ordinary',   '2022-06-01', NULL, TRUE, 'GLEIF'),
('EH_08', 'NP_12', 'NATURAL_PERSON', 'LE_04',  21.5000,  21.5000, 'Ordinary',   '2022-06-01', NULL, TRUE, 'GLEIF'),
-- Group 2: NordStern + Sanctioned Guarantor Ownership
('EH_09', 'NP_02', 'NATURAL_PERSON', 'LE_07',  55.0000,  60.0000, 'Class_A',    '2020-05-01', NULL, TRUE, 'GLEIF'),
('EH_10', 'LE_19', 'LEGAL_ENTITY',   'LE_07',  45.0000,  40.0000, 'Class_B',    '2020-05-01', NULL, TRUE, 'GLEIF'),
('EH_11', 'LE_07', 'LEGAL_ENTITY',   'LE_08', 100.0000, 100.0000, 'Ordinary',   '2020-06-15', NULL, TRUE, 'GLEIF'),
('EH_12', 'LE_07', 'LEGAL_ENTITY',   'LE_09', 100.0000, 100.0000, 'SPV_Share',  '2023-02-01', NULL, TRUE, 'GLEIF'),
('EH_13', 'NP_09', 'NATURAL_PERSON', 'LE_10', 100.0000, 100.0000, 'Ordinary',   '2019-09-01', NULL, TRUE, 'OFAC_EU_List'),
-- Group 3: Alpine BioEnergy (Dual-Class Voting vs Capital)
('EH_14', 'NP_03', 'NATURAL_PERSON', 'LE_11',  60.0000,  75.0000, 'SuperVote',  '2020-01-10', NULL, TRUE, 'GLEIF'),
('EH_15', 'NP_04', 'NATURAL_PERSON', 'LE_11',  30.0000,  15.0000, 'Common_B',   '2020-01-10', NULL, TRUE, 'GLEIF'),
('EH_16', 'LE_20', 'LEGAL_ENTITY',   'LE_11',  10.0000,  10.0000, 'Common_B',   '2021-04-20', NULL, TRUE, 'GLEIF'),
('EH_17', 'LE_11', 'LEGAL_ENTITY',   'LE_12',  90.0000,  90.0000, 'Ordinary',   '2020-03-01', NULL, TRUE, 'GLEIF'),
('EH_18', 'LE_19', 'LEGAL_ENTITY',   'LE_12',  10.0000,  10.0000, 'Ordinary',   '2022-01-01', NULL, TRUE, 'GLEIF'),
('EH_19', 'LE_11', 'LEGAL_ENTITY',   'LE_13', 100.0000, 100.0000, 'SPV_Share',  '2023-05-01', NULL, TRUE, 'GLEIF'),
('EH_20', 'LE_12', 'LEGAL_ENTITY',   'LE_14',  80.0000,  80.0000, 'Ordinary',   '2021-07-01', NULL, TRUE, 'GLEIF'),
('EH_21', 'LE_11', 'LEGAL_ENTITY',   'LE_14',  20.0000,  20.0000, 'Ordinary',   '2021-07-01', NULL, TRUE, 'GLEIF'),
-- Group 4: Meridian Maritime
('EH_22', 'NP_05', 'NATURAL_PERSON', 'LE_15',  51.0000,  51.0000, 'Ordinary',   '2018-11-01', NULL, TRUE, 'GLEIF'),
('EH_23', 'LE_20', 'LEGAL_ENTITY',   'LE_15',  49.0000,  49.0000, 'Ordinary',   '2019-02-01', NULL, TRUE, 'GLEIF'),
('EH_24', 'LE_15', 'LEGAL_ENTITY',   'LE_16',  75.0000,  75.0000, 'Ordinary',   '2019-06-01', NULL, TRUE, 'GLEIF'),
('EH_25', 'LE_19', 'LEGAL_ENTITY',   'LE_16',  25.0000,  25.0000, 'Ordinary',   '2021-09-01', NULL, TRUE, 'GLEIF'),
('EH_26', 'LE_15', 'LEGAL_ENTITY',   'LE_17', 100.0000, 100.0000, 'SPV_Share',  '2022-04-01', NULL, TRUE, 'GLEIF'),
('EH_27', 'LE_16', 'LEGAL_ENTITY',   'LE_18',  60.0000,  60.0000, 'Ordinary',   '2020-08-01', NULL, TRUE, 'GLEIF'),
('EH_28', 'LE_15', 'LEGAL_ENTITY',   'LE_18',  40.0000,  40.0000, 'Ordinary',   '2020-08-01', NULL, TRUE, 'GLEIF'),
-- Funds
('EH_29', 'NP_11', 'NATURAL_PERSON', 'LE_19',  40.0000,  40.0000, 'LP_Unit',    '2020-01-01', NULL, TRUE, 'GLEIF'),
('EH_30', 'NP_10', 'NATURAL_PERSON', 'LE_20',  65.0000,  65.0000, 'GP_Unit',    '2019-01-01', NULL, TRUE, 'GLEIF'),
-- Group 5: Hidden 3-Entity Circular Ownership Cycle (LE_21 -> LE_22 -> LE_23 -> LE_21)
('EH_31', 'LE_21', 'LEGAL_ENTITY',   'LE_22',  40.0000,  40.0000, 'SPV_Share',  '2023-01-01', NULL, TRUE, 'CoreBanking'),
('EH_32', 'LE_22', 'LEGAL_ENTITY',   'LE_23',  40.0000,  40.0000, 'Ordinary',   '2023-01-01', NULL, TRUE, 'CoreBanking'),
('EH_33', 'LE_23', 'LEGAL_ENTITY',   'LE_21',  40.0000,  40.0000, 'Ordinary',   '2023-01-01', NULL, TRUE, 'CoreBanking'),
-- Bronze Data-Quality Trap: Active ownership sum on LE_24 = 112.0% (FIN-01)
('EH_34', 'LE_01', 'LEGAL_ENTITY',   'LE_24',  60.0000,  60.0000, 'Ordinary',   '2024-01-01', NULL, TRUE, 'CoreBanking'),
('EH_35', 'LE_19', 'LEGAL_ENTITY',   'LE_24',  52.0000,  52.0000, 'Ordinary',   '2024-02-01', NULL, TRUE, 'CoreBanking');

INSERT INTO credit_facilities VALUES
('FAC_01', 'RheinWerk Senior Term Loan A',           'LE_04', 'LE_05', 'LE_01', 'LEGAL_ENTITY', 'INST-TL',  'EUR', 25000000.00, 'Active', '2024-01-15', '2029-01-15', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_02', 'RheinWerk Working Capital RCF',          'LE_04', 'LE_06', 'LE_02', 'LEGAL_ENTITY', 'INST-RCF', 'EUR', 12000000.00, 'Active', '2024-03-01', '2027-03-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_03', 'Emerald Isle Structured Bridge Loan',    'LE_03', 'LE_05', 'LE_01', 'LEGAL_ENTITY', 'INST-TL',  'EUR', 15000000.00, 'Active', '2024-06-01', '2028-06-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_04', 'NordStern Fleet Capex Term Loan',        'LE_08', 'LE_05', 'LE_07', 'LEGAL_ENTITY', 'INST-TL',  'EUR', 20000000.00, 'Active', '2023-09-01', '2028-09-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_05', 'NordStern SPV Structured Facility',      'LE_09', 'LE_06', 'LE_10', 'LEGAL_ENTITY', 'INST-TL',  'EUR', 18000000.00, 'Active', '2024-02-01', '2029-02-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_06', 'NordStern HoldCo Liquidity Line',        'LE_07', 'LE_05', NULL,    NULL,           'INST-RCF', 'EUR',  4500000.00, 'Active', '2024-05-01', '2027-05-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_07', 'Alpine BioFuels Senior Secured TLB',     'LE_12', 'LE_05', 'LE_11', 'LEGAL_ENTITY', 'INST-TL',  'EUR', 30000000.00, 'Active', '2023-11-01', '2028-11-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_08', 'Alpine Green SPV Note Facility',         'LE_13', 'LE_06', 'LE_11', 'LEGAL_ENTITY', 'INST-TL',  'CHF', 14000000.00, 'Active', '2024-04-01', '2029-04-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_09', 'Alpine Renewables UK RCF',               'LE_14', 'LE_05', 'LE_11', 'LEGAL_ENTITY', 'INST-RCF', 'GBP',  8000000.00, 'Active', '2024-07-01', '2027-07-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_10', 'Meridian Container Syndicated Loan',     'LE_16', 'LE_05', 'LE_15', 'LEGAL_ENTITY', 'INST-TL',  'EUR', 35000000.00, 'Active', '2023-07-01', '2028-07-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_11', 'Meridian Fleet SPV Vessel Finance',      'LE_17', 'LE_06', 'LE_15', 'LEGAL_ENTITY', 'INST-TL',  'USD', 22000000.00, 'Active', '2024-01-10', '2029-01-10', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_12', 'Meridian Americas Port Revolver',        'LE_18', 'LE_06', 'LE_15', 'LEGAL_ENTITY', 'INST-RCF', 'USD', 16000000.00, 'Active', '2024-08-01', '2027-08-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_13', 'Meridian HoldCo Cash Buffer',            'LE_15', 'LE_05', NULL,    NULL,           'INST-RCF', 'GBP',  3500000.00, 'Active', '2024-09-01', '2027-09-01', 'CoreBanking', '2026-12-20 10:00:00'),
('FAC_14', 'Vega SPV Cross-Border Liquidity',        'LE_22', 'LE_06', 'LE_21', 'LEGAL_ENTITY', 'INST-TL',  'CHF',  9000000.00, 'Active', '2024-02-15', '2028-02-15', 'CoreBanking', '2026-12-20 10:00:00'),
-- Bronze Data-Quality Trap: Active loan on Dissolved entity LE_25 (FIN-04)
('FAC_15', 'Dormant Shell Legacy Bridge',            'LE_25', 'LE_05', NULL,    NULL,           'INST-TL',  'EUR',  6000000.00, 'Active', '2022-01-01', '2027-01-01', 'CoreBanking', '2026-12-20 10:00:00');

INSERT INTO collaterals VALUES
('COL_01', 'FAC_01', 'IndustrialRealEstate', 'EUR', 18000000.00, 'LE_04', 'CoreBanking'),
('COL_02', 'FAC_02', 'TradeReceivables',     'EUR',  8000000.00, 'LE_04', 'CoreBanking'),
('COL_03', 'FAC_03', 'CashDepositEscrow',    'EUR', 12000000.00, 'LE_03', 'CoreBanking'),
('COL_04', 'FAC_04', 'LogisticsFleetAssets', 'EUR', 15000000.00, 'LE_08', 'CoreBanking'),
('COL_05', 'FAC_05', 'PledgedSPVShares',     'EUR', 10000000.00, 'LE_07', 'CoreBanking'),
('COL_06', 'FAC_07', 'BiorefineryPlant',     'EUR', 24000000.00, 'LE_12', 'CoreBanking'),
('COL_07', 'FAC_08', 'GreenBondReserve',     'CHF', 11000000.00, 'LE_13', 'CoreBanking'),
('COL_08', 'FAC_10', 'ContainerVessels',     'EUR', 28000000.00, 'LE_16', 'CoreBanking'),
('COL_09', 'FAC_11', 'VesselFirstMortgage',  'USD', 18000000.00, 'LE_17', 'CoreBanking'),
('COL_10', 'FAC_12', 'TerminalLeaseRights',  'USD', 12000000.00, 'LE_18', 'CoreBanking');