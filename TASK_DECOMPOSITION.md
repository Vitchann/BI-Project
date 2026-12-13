# Task Decomposition — Olist BI & Decision Support System

**Team:** Viet (Việt) and Phong  
**Dataset scope:** July 1–December 31, 2017 (order purchase date)  
**Approach:** Parallel development with a shared warehouse and KPI contract.

## 1. Ownership and status

- **Viet:** Data Engineering, SQL Server, SSIS, and Decision Tree classification.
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
| V06 | [ ] | Finalize warehouse design | ERD, grain, keys | Drafted; J01 |
| V07 | [ ] | Finalize data dictionary | `docs/warehouse/data_dictionary.md` | Drafted; V06 |
| V08 | [ ] | Source-to-target mapping | `docs/warehouse/source_to_target_mapping.md` | Drafted; V04, V06 |
| V09 | [ ] | Initialize databases | `01_create_databases.sql` | Script drafted; execution unconfirmed |
| V10 | [ ] | Create nine staging tables | `02_create_staging_tables.sql` | V08, V09 |
| V11 | [ ] | Create geography reference | `03_create_reference_tables.sql` | V09 |
| V12 | [ ] | Create six dimensions | `04_create_dimension_tables.sql` | J02, V09 |
| V13 | [ ] | Create four facts | `05_create_fact_tables.sql` | V12 |
| V14 | [ ] | Seed date and unknown members | `06_seed_dimensions.sql` | V12 |
| V15 | [ ] | Load staging via SSIS | `01_Load_Staging.dtsx` | V04, V10 |
| V16 | [ ] | Load reference and dimensions | `02_Load_Dimensions.dtsx` | V11, V12, V14, V15 |
| V17 | [ ] | Load facts via SSIS | `03_Load_Facts.dtsx` | V13, V16 |
| V18 | [ ] | Orchestrate ETL | `00_Master_ETL.dtsx` | V15–V17 |
| V19 | [ ] | Validate warehouse | `07_validate_data_warehouse.sql`, validation report | V18 |
| V20 | [ ] | Hand over warehouse | `Olist_DW.bak`, restore instructions | V19 |
| V21 | [x] | Prepare classification features | Order-level feature dataset | Completed in `data_mining/decision_tree/` |
| V22 | [x] | Train Decision Tree | Classification notebook | Completed; temporal validation and saved pipeline |
| V23 | [x] | Evaluate classifier | Confusion matrix, precision, recall, F1 | Completed; November–December holdout |
| V24 | [x] | Recommend delivery-risk actions | Decision support recommendations | Completed; deployment not recommended at measured performance |
| V25 | [ ] | Document engineering and classification | Technical report section | V19, V24 |

### Definition of Done

- All nine processed CSVs load successfully into staging.
- The warehouse contains six dimensions, four facts and one geography reference table, with validated keys and grain.
- ETL runs in dependency order and can be rerun without unintended duplicates.
- Order counts, item values, freight and payments reconcile against the processed data at their respective grains.
- Classification uses only features available at the defined prediction time, with a held-out evaluation set and no target leakage.
- Phong receives a tested backup, schema documentation and reproducible scripts.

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
- RFM uses `customer_unique_id` and a documented reference date and monetary-value definition.
- Cluster selection is supported by evaluation and interpretable segment profiles.
- SSAS Multidimensional cube deploys and processes successfully; measure groups respect dimension relationships and fact grain.
- MDX results reconcile with SQL reference queries; unsupported dimension/measure combinations are not presented as valid results.
- Power BI and Excel reports connect to the intended analytical source and support the agreed business questions.

## 4. Joint tasks

| ID | Done | Task | Dependency / Status |
|---|---|---|---|
| J01 | [ ] | Approve ten business questions | Drafted |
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
    A[Processed dataset - completed] --> B[Viet: DW design and SQL]
    A --> C[Phong: KPI and dashboard design]
    A --> D[Phong: RFM and K-means]
    A --> E[Viet: Decision Tree]
    B --> F[SSIS ETL and validation]
    C --> B
    F --> G[Warehouse backup and handover]
    G --> H[Phong: SSAS cube]
    H --> I[MDX, Power BI and Excel]
    D --> J[Integration and final report]
    E --> J
    I --> J
```

Phong can prepare KPIs, dashboard wireframes, the SSAS project and clustering while Viet builds the warehouse. Cube processing requires a populated warehouse. Both members must agree on the schema and KPI contract before finalizing their dependent work.

## 6. Proposed seven-day schedule

| Day | Viet | Phong |
|---|---|---|
| 1 | Finalize ERD, dictionary and mapping; initialize databases | Environment, business questions and KPIs |
| 2 | Staging, reference, dimension and fact DDL | Wireframes, RFM preparation |
| 3 | SSIS staging and dimensions | K-means selection and training |
| 4 | SSIS facts, validation and handover | Segment profiling, restore DW, start SSAS |
| 5 | Classification features and training | Cube, hierarchies, measures and MDX |
| 6 | Model evaluation and documentation | Power BI, Excel and documentation |
| 7 | Integration, testing, report and presentation | Integration, testing, report and presentation |

This is a provisional schedule, not a confirmed deadline or effort estimate.

## 7. Repository ownership

| Path | Owner |
|---|---|
| `data/` | Both; Viet maintains processed dataset |
| `notebook/` | Viet |
| `docs/warehouse/`, `sql/`, `ssis/` | Viet |
| `docs/business/`, `ssas/`, `mdx/`, `powerbi/`, `excel/` | Phong |
| `data_mining/classification/` | Viet |
| `data_mining/clustering/` | Phong |
| `reports/`, `README.md`, `TASK_DECOMPOSITION.md` | Both |

Use feature branches and focused commits. Share large CSVs and database backups through an agreed storage location rather than committing them to Git. Do not commit credentials or machine-specific connection secrets.

## 8. Warehouse handover checklist

- [ ] Nine processed CSVs and validation summary.
- [ ] Approved ERD, data dictionary and source-to-target mapping.
- [ ] SQL scripts and SSIS project with configurable paths and connections.
- [ ] `Olist_DW.bak` and restore instructions (compatible SQL Server version).
- [ ] Reconciliation results and known data-quality limitations.
- [ ] Phong confirms successful restore and access.

## 9. Current progress baseline

| Owner | Completed | Total |
|---|---:|---:|
| Viet | 9 | 25 |
| Phong | 0 confirmed | 25 |
| Both | 0 confirmed | 10 |
| Total | 9 | 60 |

Confirmed completion rate: **15.0% by task count**, not by effort. Data preparation completion is based on Viet's report, not an independent rerun. Decision Tree notebooks were executed and their outputs retained. SQL Server connectivity was demonstrated; database initialization and SSAS Multidimensional mode remain unverified. The proposed task split and schedule should be reviewed by both members. Update this file as deliverables are verified.
