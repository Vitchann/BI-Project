# Task Decomposition — Olist BI & Decision Support System

**Team:** Viet (Việt) and Phong  
**Dataset scope:** July 1–December 31, 2017 (order purchase date)  
**Approach:** Parallel development with a shared warehouse and KPI contract.

## 1. Ownership and status

- **Viet:** Data Engineering, SQL Server, SSIS, and Decision Tree multiclass delivery delay severity classification.
- **Phong:** Business Intelligence, SSAS, MDX, reporting, and K-means clustering.
- **Both:** Requirements approval, integration, validation, and final submission.

`[x]` = completed as reported; `[ ]` = outstanding. **Drafted** means a preliminary design exists but has not been approved or implemented. Phong's progress has not yet been confirmed.

## 2. Viet — Data Engineering & Classification

| ID | Done | Task | Deliverable | Dependency / Status |
|---|---|---|---|---|
| V01 | [x] | Data understanding | `01_data_understanding.ipynb` | Completed |
| V02 | [x] | Data filtering | `02_data_filtering.ipynb` | V01 |
| V03 | [x] | Data cleaning | `03_data_cleaning.ipynb` | V02 |
| V04 | [x] | Data validation | `04_data_validation.ipynb`, processed CSVs | V03 |
| V05 | [x] | Environment setup | SQL Server, SSMS, Visual Studio; verified SQL connection | Completed |
| V06 | [x] | Finalize warehouse design | Implemented fact constellation, grain, keys | Implementation confirmed; formal documentation review pending |
| V07 | [ ] | Finalize data dictionary | `docs/warehouse/data_dictionary.md` | Drafted; V06 |
| V08 | [ ] | Source-to-target mapping | `docs/warehouse/source_to_target_mapping.md` | Drafted; V04, V06 |
| V09 | [x] | Initialize databases | `01_create_databases.sql` | Executed |
| V10 | [x] | Create nine staging and four fact-loading tables | `02_create_staging_tables.sql` | DDL aligned with package 03 destinations |
| V11 | [x] | Create geography reference | `03_create_reference_tables.sql` | V09 |
| V12 | [x] | Create six dimensions | `04_create_dimension_tables.sql` | J02, V09 |
| V13 | [x] | Create four facts | `05_create_fact_tables.sql` | V12 |
| V14 | [x] | Seed date and unknown members | `06_seed_dimensions.sql` | V12 |
| V15 | [x] | Load staging via SSIS | `01_Load_Staging.dtsx` | CSV conversion, nine staging loads and validation; successful current-environment run |
| V16 | [x] | Load reference and dimensions | `02_Load_Dimensions.dtsx` | Lookup and SCD Type 1 updates; successful current-environment run |
| V17 | [x] | Load facts via SSIS | `03_Load_Facts.dtsx` | Four intermediate tables, transactional fact publishing and validation; successful current-environment run |
| V18 | N/A | Master ETL orchestration | Out of scope | Three packages run manually in order |
| V19 | [x] | Validate warehouse | Embedded SSIS checks and SSMS reconciliation | Four facts total 127,494; all warehouse tables total 184,494 in current environment |
| V20 | [x] | Back up warehouse and prepare handover | `Olist_DW.bak`, restore instructions | Backup reported complete; Phong restore unconfirmed |
| V21 | [x] | Prepare severity dataset and validate class bands | `01_data_preparation.ipynb`; four-class target from DelayDays | Completed; processed cohort reconciled |
| V22 | [x] | Train multiclass Decision Tree | `02_model_training.ipynb`; dummy, default and tuned trees | Completed; E01/E02/E03 evaluated |
| V23 | [x] | Evaluate severity classifier | `03_model_evaluation.ipynb`; macro-F1, balanced accuracy, per-class metrics, ordinal error | Completed; severe detection remains poor |
| V24 | [x] | Recommend severity-based logistics actions | Risk tiers and evidence-based monitoring priorities | Completed as conditional actions; no deployment recommended |
| V25 | [ ] | Document engineering and severity classification | Technical report section | V19, V24 |

### Definition of Done

- All nine processed CSVs load successfully into staging.
- The warehouse contains six dimensions, four facts and one geography reference table, with validated keys and grain.
- ETL packages have run successfully in dependency order; full pipeline rerun remains unconfirmed. No Master ETL is required.
- Order counts, item values, freight and payments reconcile against the processed data at their respective grains.
- Severity classification uses only purchase-time features, with held-out evaluation, explicit label availability and no target leakage. All four classes are assessed against a majority baseline.
- Backup is prepared; Phong confirms compatible SQL Server restore and access before integration.

### Revised Decision Tree acceptance criteria

- Derive four ordered labels from existing `FactOrder.DelayDays` (0, 1–3, 4–7, 8+ days) without modifying SQL or SSIS. Independently counted raw eligible cohort: 27,580 / 557 / 503 / 854 orders respectively; reconcile processed data and warehouse counts before fitting.
- Reuse the three existing Decision Tree notebooks. Treat prior binary experiments as historical, not completed multiclass work.
- Freeze class bands before evaluation; document imbalance, temporal drift, label availability and any training-only preprocessing.
- Compare dummy/default/tuned trees. Use macro-F1 for model selection with per-class recall and average precision as supporting metrics. Report severe-delay recall and ordinal class error. Separate retrospective benchmarks from availability-aware evaluation.
- Report actual output and limitations; weak performance is acceptable as an honest academic finding, not evidence of production readiness.
- Keep one final dataset and one selected pipeline, one metrics CSV, necessary figures and existing README. No extra logs, duplicate notebooks or temporary scripts. Use focused commits; no automatic push or merge.

## 3. Phong — Business Intelligence & Clustering

| ID | Done | Task | Deliverable | Dependency / Status |
|---|---|---|---|---|
| P01 | [ ] | Set up environment | SQL Server, SSMS, Visual Studio, SSAS Multidimensional and project extension | Pending confirmation |
| P02 | [ ] | Review ten business questions | `docs/business/business_questions.md` | Drafted |
| P03 | [ ] | Define KPIs | `docs/business/kpi_dictionary.md` | P02 |
| P04 | [ ] | Design dashboard wireframes | Dashboard layout | P02, P03 |
| P05 | [ ] | Engineer RFM features | Customer-level RFM dataset | V04 |
| P06 | [ ] | Prepare clustering data | Scaling and outlier policy | P05 |
| P07 | [ ] | Select cluster count | Elbow and silhouette analysis | P06 |
| P08 | [ ] | Train K-means | Clustering notebook | P07 |
| P09 | [ ] | Profile customer segments | Cluster summary | P08 |
| P10 | [ ] | Recommend segment strategies | Customer targeting recommendations | P09 |
| P11 | [ ] | Restore warehouse | Local `Olist_DW` | V20, P01 |
| P12 | [ ] | Initialize SSAS project | Multidimensional project | P01 |
| P13 | [ ] | Configure data source | SSAS connection | P11, P12 |
| P14 | [ ] | Create data source view | SSAS DSV | P13 |
| P15 | [ ] | Configure dimensions | Attributes and relationships | P14 |
| P16 | [ ] | Configure hierarchies | Date, product and geography | P15 |
| P17 | [ ] | Build OLAP cube | `OlistCube` | P15 |
| P18 | [ ] | Configure measure groups | Sales, Order, Payment, Review | P17 |
| P19 | [ ] | Implement calculated measures and KPIs | MDX calculations | P18, J03 |
| P20 | [ ] | Deploy and process cube | Working SSAS cube | P16, P19 |
| P21 | [ ] | Answer ten business questions | Ten MDX queries and results | P20 |
| P22 | [ ] | Develop Power BI dashboard | `.pbix` report | P04, P20 |
| P23 | [ ] | Develop Excel OLAP analysis | PivotTables and PivotCharts | P20 |
| P24 | [ ] | Interpret business results | Insights and recommendations | P21–P23 |
| P25 | [ ] | Document BI and clustering | Technical report section | P10, P24 |

### Definition of Done

- All ten business questions have agreed definitions, filters, denominators and measurable KPIs.
- RFM uses `customer_unique_id`, delivered purchases, reference date 2018-01-01, distinct order frequency and merchandise value excluding freight.
- Cluster selection is supported by evaluation and interpretable segment profiles.
- SSAS Multidimensional cube deploys and processes successfully; measure groups respect dimension relationships and fact grain.
- MDX results reconcile with SQL reference queries; unsupported dimension/measure combinations are not presented as valid results.
- Power BI and Excel reports connect to the intended analytical source and support the agreed business questions.

## 4. Joint tasks

| ID | Done | Task | Dependency / Status |
|---|---|---|---|
| J01 | [x] | Agree ten business questions | Existing ten questions retained |
| J02 | [ ] | Approve warehouse schema and grain | V06–V08; drafted |
| J03 | [ ] | Approve KPI definitions | P03, J01 |
| J04 | [ ] | Integrate ETL, cube, reports and models | V20, P20, V23, P09 |
| J05 | [ ] | End-to-end testing and reconciliation | J04, P21–P23 |
| J06 | [ ] | Consolidate decision support recommendations | V24, P10, P24 |
| J07 | [ ] | Final report | V25, P25, J05, J06 |
| J08 | [ ] | Presentation slides | J07 |
| J09 | [ ] | Demo video (if required) | J05 |
| J10 | [ ] | Final submission | J07–J08; J09 if required |

## 5. Parallel execution plan

```mermaid
flowchart TD
    A[Processed dataset - completed] --> B[Warehouse and three SSIS packages - completed]
    B --> C[Backup - completed]
    C --> D[Phong: restore and SSAS cube]
    D --> E[Phong: MDX, Power BI and Excel]
    A --> F[Viet: revised severity Decision Tree]
    A --> G[Phong: RFM and K-means]
    E --> H[Joint reconciliation and final report]
    F --> H
    G --> H
```

The revised mining problem does not block Phong's BI or clustering work. No database reload or schema change is required. Both members retain the existing ten business questions and KPI definitions.

## 6. Remaining work sequence

| Phase | Viet | Phong |
|---|---|---|
| 1 | Reconcile severity counts; revise dataset notebook | Confirm restore, SSAS environment and KPI contract; prepare RFM |
| 2 | Train and validate multiclass tree | Build cube, dimensions and measures; train K-means |
| 3 | Evaluate, interpret and document tree | Process cube, run MDX and build reports; profile clusters |
| 4 | Complete engineering and mining report | Complete BI and clustering report |
| 5 | Joint validation, report, slides and demo | Joint validation, report, slides and demo |

This is a dependency-based plan, not a new deadline or a claim of completed work.

## 7. Repository ownership

| Path | Owner |
|---|---|
| `data/` | Both; Viet maintains processed dataset |
| `notebook/` | Viet |
| `docs/warehouse/`, `sql/`, `ssis/` | Viet |
| `docs/business/`, `ssas/`, `mdx/`, `powerbi/`, `excel/` | Phong |
| `data_mining/decision_tree/` | Viet |
| `data_mining/kmeans/` | Phong |
| `reports/`, `README.md`, `TASK_DECOMPOSITION.md` | Both |

Use feature branches and focused commits. Share large CSVs and database backups through an agreed storage location rather than committing them to Git. Do not commit credentials or machine-specific connection secrets.

## 8. Warehouse handover checklist

- [x] Nine processed CSVs and validation results (team-reported).
- [ ] Approved ERD, data dictionary and source-to-target mapping.
- [x] SQL scripts synchronized with SSIS intermediate table metadata and project package versions.
- [ ] Connection Managers configured and packages executed on the receiving machine; current defaults use local paths and `localhost`.
- [x] `Olist_DW.bak` and restore instructions (SQL Server 2025 or compatible newer version; backup reported complete).
- [x] Warehouse reconciliation results; remaining limitations documented in README.
- [ ] Phong confirms successful restore and access.

## 9. Current progress baseline

| Owner | Completed | Applicable tasks |
|---|---:|---:|
| Viet | 21 | 24 |
| Phong | 0 confirmed | 25 |
| Both | 1 | 10 |
| Total | 22 | 59 |

V18 is excluded because Master ETL was removed from scope. The three SSIS packages have completed successfully in the current environment, with 10,653 geography rows, 46,347 dimension rows including the unknown members and dates, and 127,494 fact rows (184,494 total). This review checked SQL and DTSX compatibility without executing ETL on a new machine. Documentation tasks V07–V08 remain open while the untracked warehouse drafts are reviewed. The multiclass Decision Tree notebooks were executed and their results retained; the selected model is not suitable for deployment. Phong's actual progress and restore remain unconfirmed. Update checkboxes only when deliverables are verified.
