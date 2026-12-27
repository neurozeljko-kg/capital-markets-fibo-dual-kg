# Entity Resolution & MDM Survivorship Report

- **Input CRM/Bloomberg Records:** 18
- **Auto-Merged (Deterministic + Probabilistic):** 12
- **Human Review Queue:** 3
- **New Entities (Below Threshold):** 3
- **Precision / Recall / F1:** **1.0 / 1.0 / 1.0** (`FP=0`, `FN=0`)
- **Exact Disposition Accuracy:** **100.0%**
- **MDM Attribute Conflicts Logged:** 14

## Linked External Identifiers (Zero `owl:sameAs`)

| External ID | Source | Raw Name | Canonical Entity | Method | Confidence |
| :--- | :--- | :--- | :--- | :--- | :---: |
| `CRM_001` | `CRM_Legacy` | RheinWerk Industrial G.m.b.H. | `LE_04` | `deterministic_lei` | 1.0000 |
| `CRM_002` | `Bloomberg` | LuxBridge Intermediate SARL | `LE_02` | `deterministic_bic` | 0.9900 |
| `CRM_003` | `CRM_Legacy` | Helvetia Private Holdco A.G. | `LE_01` | `probabilistic_monge_elkan_soft_jaccard` | 1.0000 |
| `CRM_004` | `CRM_Legacy` | Rheinwerk Industrials GmbH | `LE_04` | `probabilistic_monge_elkan_soft_jaccard` | 0.9923 |
| `CRM_005` | `Bloomberg` | NordStern Logistics Holding | `LE_07` | `probabilistic_monge_elkan_soft_jaccard` | 1.0000 |
| `CRM_006` | `CRM_Legacy` | NordStern Funding SPV 1 S.a.r.l. | `LE_09` | `probabilistic_monge_elkan_soft_jaccard` | 1.0000 |
| `CRM_007` | `Bloomberg` | Alpine BioFuels Deutschland G.m.b.H. | `LE_12` | `deterministic_lei` | 1.0000 |
| `CRM_008` | `CRM_Legacy` | Meridian Container Line GmbH | `LE_16` | `probabilistic_monge_elkan_soft_jaccard` | 0.9887 |
| `CRM_009` | `Bloomberg` | Meridian Maritime Holding PLC | `LE_15` | `deterministic_bic` | 0.9900 |
| `CRM_010` | `CRM_Legacy` | Volga Trade Guarantee Holdings | `LE_10` | `deterministic_lei` | 1.0000 |
| `CRM_011` | `CRM_Legacy` | Alpine Green Bond SPV | `LE_13` | `probabilistic_monge_elkan_soft_jaccard` | 1.0000 |
| `CRM_012` | `CRM_Legacy` | Emerald Isle Captial DAC | `LE_03` | `probabilistic_monge_elkan_soft_jaccard` | 0.9906 |

## MDM Survivorship Conflict Log

| Conflict ID | Entity | Attribute | Winning (Source) | Overridden (Source) | Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `MDM_CONF_001` | `LE_04` | `legal_name` | RheinWerk Industrial GmbH (`GLEIF`) | RheinWerk Industrial G.m.b.H. (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_002` | `LE_02` | `legal_name` | LuxBridge Intermediate S.a r.l. (`GLEIF`) | LuxBridge Intermediate SARL (`Bloomberg`) | `source_priority(1<=3)` |
| `MDM_CONF_003` | `LE_01` | `legal_name` | Helvetia Private HoldCo AG (`GLEIF`) | Helvetia Private Holdco A.G. (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_004` | `LE_04` | `entity_status_code` | ACTIVE (`GLEIF`) | IN_LIQUIDATION (`CRM_Legacy`) | `source_priority(1<4)` |
| `MDM_CONF_005` | `LE_04` | `legal_name` | RheinWerk Industrial GmbH (`GLEIF`) | Rheinwerk Industrials GmbH (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_006` | `LE_07` | `legal_name` | NordStern Logistics Holding AG (`GLEIF`) | NordStern Logistics Holding (`Bloomberg`) | `source_priority(1<=3)` |
| `MDM_CONF_007` | `LE_09` | `legal_name` | NordStern Funding SPV I S.a r.l. (`GLEIF`) | NordStern Funding SPV 1 S.a.r.l. (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_008` | `LE_12` | `legal_name` | Alpine BioFuels Deutschland GmbH (`GLEIF`) | Alpine BioFuels Deutschland G.m.b.H. (`Bloomberg`) | `source_priority(1<=3)` |
| `MDM_CONF_009` | `LE_16` | `legal_name` | Meridian Container Lines GmbH (`GLEIF`) | Meridian Container Line GmbH (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_010` | `LE_15` | `legal_name` | Meridian Maritime Holdings PLC (`GLEIF`) | Meridian Maritime Holding PLC (`Bloomberg`) | `source_priority(1<=3)` |
| `MDM_CONF_011` | `LE_10` | `entity_status_code` | ACTIVE (`GLEIF`) | DISSOLVED (`CRM_Legacy`) | `source_priority(1<4)` |
| `MDM_CONF_012` | `LE_10` | `legal_name` | Volga Trade Guarantee Holdings Ltd (`GLEIF`) | Volga Trade Guarantee Holdings (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_013` | `LE_13` | `legal_name` | Alpine Green Bond SPV DAC (`GLEIF`) | Alpine Green Bond SPV (`CRM_Legacy`) | `source_priority(1<=4)` |
| `MDM_CONF_014` | `LE_03` | `legal_name` | Emerald Isle Capital DAC (`GLEIF`) | Emerald Isle Captial DAC (`CRM_Legacy`) | `source_priority(1<=4)` |
