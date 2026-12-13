# Olist Decision Support System

A Business Intelligence (BI) and Decision Support System (DSS) for the Brazilian e-commerce marketplace, developed by **Phong and Viet** as an academic team project.

**Status:** Data preparation, warehouse implementation, SSIS loading, validation and backup completed (team-reported). Multiclass delivery delay severity experiments are completed but the selected tree is not suitable for deployment. SSAS, reporting and K-means progress awaits confirmation from Phong.

## 1. Project overview

The project transforms transactional e-commerce data into an analytical warehouse, an OLAP cube, management reports and data mining models. Its purpose is to support evidence-based decisions about sales, customers, sellers, logistics and operations rather than merely visualize raw data.

### Business objectives

- Monitor sales performance and identify high-value product categories.
- Identify priority markets and customer purchasing patterns.
- Evaluate seller performance.
- Identify delivery delays and freight-charge patterns; investigate predicted delay severity to prioritize logistics monitoring.
- Monitor customer satisfaction, payment behavior and order cancellations.

## 2. Dataset and scope

Source: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

The cohort includes orders purchased from **2017-07-01 inclusive to 2018-01-01 exclusive**. All order statuses are retained, along with related items, payments, reviews, customers, products and sellers. Related delivery and review events may occur after the purchase window. Currency: BRL.

| Source CSV (without `.csv`)         | Purpose                               |
|-------------------------------------|---------------------------------------|
| `olist_orders_dataset`              | Order lifecycle and status            |
| `olist_order_items_dataset`         | Products, sellers, prices and freight |
| `olist_customers_dataset`           | Customer identity and geography       |
| `olist_products_dataset`            | Product attributes                    |
| `olist_sellers_dataset`             | Seller attributes                     |
| `olist_order_payments_dataset`      | Payment methods and values            |
| `olist_order_reviews_dataset`       | Customer feedback                     |
| `olist_geolocation_dataset`         | ZIP-level geographic reference        |
| `product_category_name_translation` | Category translation                  |

The preparation pipeline preserves raw data, filters related records by keys, cleans data and validates relational integrity. Geographic records are consolidated to one row per ZIP prefix. Missing coordinates and invalid chronology are flagged rather than silently removing business transactions. Actual counts must be taken from notebook outputs.

## 3. Technology stack

| Layer            | Technology                                                              |
|------------------|-------------------------------------------------------------------------|
| Data preparation | Python, pandas, NumPy, Matplotlib, Jupyter Notebook                     |
| Database         | Microsoft SQL Server, T-SQL, SSMS                                       |
| ETL              | SQL Server Integration Services (SSIS), Visual Studio / SSDT extensions |
| OLAP             | SQL Server Analysis Services (SSAS Multidimensional), MDX               |
| Reporting        | Power BI Desktop, Microsoft Excel PivotTables                           |
| Data mining      | Python, scikit-learn (Decision Tree and K-means)                         |
| Collaboration    | Git, GitHub, VS Code                                                    |

## 4. System architecture

``` mermaid
flowchart TD
    A[Olist CSV files] --> B[Python data preparation]
    B --> C[Processed CSV files]
    C --> D[SSIS staging load]
    D --> E[Olist_Staging]
    E --> F[SSIS dimensional ETL]
    F --> G[Olist_DW]
    G --> H[SSAS Multidimensional OlistCube]
    H --> I[MDX queries]
    H --> J[Power BI and Excel]
    C --> K[Data mining: Decision Tree and K-means]
    I --> L[Decision support]
    J --> L
    K --> L
```

## 5. Business questions

| ID   | Area                  | Business question                                                                       | Key metrics                                                    | Fact groups  |
|------|-----------------------|-----------------------------------------------------------------------------------------|----------------------------------------------------------------|--------------|
| BQ01 | Sales Trend           | How do delivered merchandise sales and order volumes change across months and quarters? | GMV, orders, MoM, QoQ                                          | Sales, Order |
| BQ02 | Product Category      | Which product categories contribute the most to sales value and volume?                 | GMV, items sold, sales share, average selling price            | Sales        |
| BQ03 | Geographical Market   | Which customer states and cities generate the highest demand and sales value?           | GMV, orders, unique customers, AOV                             | Sales, Order |
| BQ04 | Customer Behavior     | How do customers differ in purchase frequency, order value and repeat purchasing?       | AOV, frequency, repeat customer rate                           | Order        |
| BQ05 | Seller Performance    | Which sellers perform best in sales value, volume and average selling price?            | GMV, items sold, distinct orders, average selling price        | Sales        |
| BQ06 | Delivery Performance  | How do delivery times and late delivery rates vary by region and month?                 | Delivery days, late rate, on-time rate, delay days             | Order        |
| BQ07 | Freight Analysis      | How do freight charges vary by product category and customer region?                    | Freight value, freight per item, freight-to-sales ratio        | Sales        |
| BQ08 | Customer Satisfaction | How does customer satisfaction vary across time and regions?                            | Average review score, positive and negative review rates       | Review       |
| BQ09 | Payment Behavior      | Which payment methods and installment options are preferred?                            | Payment value, payment records, method share, installments     | Payment      |
| BQ10 | Order Cancellation    | How do cancellation rates vary by time and customer region?                             | Orders, canceled orders, cancellation rate, unavailable orders | Order        |

## 6. KPI conventions

| KPI                             | Definition                                                                              |
|---------------------------------|-----------------------------------------------------------------------------------------|
| GMV                             | Sum of item prices for delivered orders; excludes freight                               |
| Total orders                    | Distinct order IDs across all statuses                                                  |
| Items sold                      | Item rows belonging to delivered orders                                                 |
| AOV                             | Delivered GMV / delivered orders                                                        |
| Average selling price           | Delivered GMV / items sold                                                              |
| Sales share                     | Group GMV / total GMV within the selected comparison scope                              |
| MoM / QoQ                       | (Current GMV - prior period GMV) / prior period GMV                                     |
| Unique purchasing customers     | Distinct customer_unique_id among delivered orders                                      |
| Purchase frequency              | Delivered orders / unique purchasing customers                                          |
| Repeat customer rate            | Customers with at least two delivered orders / unique purchasing customers              |
| Delivery days                   | Actual delivery timestamp minus purchase timestamp, in days, for valid delivered orders |
| Late delivery rate              | Eligible late orders / eligible delivered orders                                        |
| On-time rate                    | Eligible on-time orders / eligible delivered orders                                     |
| Average delay                   | Mean positive delay among eligible late orders                                          |
| Freight-to-sales ratio          | Delivered freight / delivered GMV, using the same cohort                                |
| Average review score            | Sum of scores / review records                                                          |
| Positive / negative review rate | Scores 4–5 / scores 1–2 respectively, divided by review records                         |
| Payment method share            | Method payment value / total payment value                                              |
| Cancellation rate               | Canceled orders / all orders                                                            |

Return NULL/N/A for undefined ratios or missing comparison periods. GMV is not Olist net revenue or profit. Freight is a recorded charge, not necessarily actual logistics cost. Late delivery uses calendar dates: delivery on the promised day is on time. For eligible delivered orders, DelayDays = max(0, actual delivery date - estimated delivery date); ineligible orders have NULL DelayDays and IsLate. Payment reporting uses purchase date as a proxy, not an actual payment timestamp. Repeat purchasing is limited to the observation window.

## 7. Data warehouse design

Implemented Kimball fact constellation with conformed dimensions, integer surrogate keys, retained business keys, SCD Type 1 and a reproducible full-load strategy.

| Fact        | Grain              | Unique business key         | Dimensions                              |
|-------------|--------------------|-----------------------------|-----------------------------------------|
| FactSales   | One order item     | OrderID + OrderItemID       | Date, Customer, Product, Seller, Status |
| FactOrder   | One order          | OrderID                     | Date roles, Customer, Status            |
| FactPayment | One payment record | OrderID + PaymentSequential | Purchase Date, Customer, Payment Type   |
| FactReview  | One review record  | ReviewID + OrderID | Purchase Date, Review Date, Customer    |

| Dimension / reference | Key attributes                                              |
|-----------------------|-------------------------------------------------------------|
| DimDate               | DateKey, date, year, quarter, month, day                    |
| DimCustomer           | CustomerKey, CustomerID, CustomerUniqueID, city, state, ZIP |
| DimProduct            | ProductKey, ProductID, category, physical attributes        |
| DimSeller             | SellerKey, SellerID, city, state, ZIP                       |
| DimOrderStatus        | StatusKey, StatusName                                       |
| DimPaymentType        | PaymentTypeKey, PaymentType                                 |
| RefGeography          | ZIP prefix, coordinates; ETL reference only                 |

Use role-playing date dimensions and cover all relevant event dates. Preserve source customer and seller city/state; use geography to enrich coordinates. Aggregate item values to order grain before loading FactOrder. Never join detailed facts directly to compute totals. Unknown dimension members must be distinguishable from valid records. The review composite business key is ReviewID + OrderID. FactOrder already contains DelayDays, IsLate and IsDeliveryEligible; severity labels are derived in the mining layer without changing the warehouse.

## 8. ETL and OLAP

Implemented SSIS packages, executed manually in this order: `01_Load_Staging.dtsx` → `02_Load_Dimensions.dtsx` → `03_Load_Facts.dtsx`. Validation is embedded in each package. Master ETL, separate validation/cube-processing packages, scheduling and incremental loading are outside the agreed scope.

Load nine staging tables, geographic reference and six dimensions before four facts. Reconcile row counts, keys, order status counts, product values, freight and payment values with processed sources. The full-load design uses staging truncation, dimension upserts and fact replacement; a continuous end-to-end rerun has not been independently confirmed. Each fact load commits separately.

Reported warehouse row counts:

| Table | Rows |
|---|---:|
| RefGeography | 10,653 |
| DimDate | 1,462 |
| DimCustomer | 30,491 |
| DimProduct | 12,896 |
| DimSeller | 1,485 |
| DimOrderStatus | 8 |
| DimPaymentType | 5 |
| FactSales | 34,555 |
| FactOrder | 30,490 |
| FactPayment | 32,001 |
| FactReview | 30,448 |
| **Total** | **184,494** |

The `Olist_DW.bak` backup is shared outside Git. Restore requires SQL Server 2025 or a compatible newer version; successful restore on Phong’s machine remains unconfirmed.

Build `OlistCube` with Sales, Order, Payment and Review measure groups. Configure date and geography hierarchies, distinct counts and calculated measures. Ratios and averages must be derived from additive numerators and appropriate denominators, not averages of averages. Validate all ten MDX queries against independent SQL results.

## 9. Reporting and data mining

Planned dashboard pages: Executive Sales Overview (BQ01–02), Customer & Market (BQ03–04), Seller Performance (BQ05), Logistics (BQ06–07), Operational Analytics (BQ08–10). Excel PivotTables provide interactive OLAP exploration.

| Proposed model | Objective                         | Evaluation                                                |
|----------------|-----------------------------------|-----------------------------------------------------------|
| K-means        | RFM customer segmentation         | Silhouette, cluster sizes, stability and interpretability |
| Decision Tree  | Multiclass delivery delay severity prediction | Macro-F1, balanced accuracy, per-class precision/recall/F1, confusion matrix, one-vs-rest average precision |

### Decision Tree — Delivery Delay Severity Prediction (Viet)

Predict an eligible order's eventual delivery-delay severity using information available at purchase time. The revised task replaces binary classification with four ordered classes, implemented using `DecisionTreeClassifier`. It supports evaluation of logistics monitoring priorities; it does not prescribe deployment before validation.

`DelayDays = max(0, actual_delivery_calendar_date - estimated_delivery_calendar_date)` in whole days. Use the existing FactOrder eligibility rule: delivered status, valid actual delivery at or after purchase, and estimated calendar date at or after purchase date. Exclude ineligible orders from supervised training and report exclusions.

| Class | Severity | DelayDays | Orders | Share | Illustrative action if validated |
|---|---|---|---:|---:|---|
| 0 | On Time | 0 | 27,580 | 93.51% | Routine monitoring |
| 1 | Minor Delay | 1–3 | 557 | 1.89% | Monitor |
| 2 | Moderate Delay | 4–7 | 503 | 1.71% | Prioritize review |
| 3 | Severe Delay | 8+ | 854 | 2.90% | Escalate for review |
| | Total | | 29,494 | 100% | |

Counts were independently calculated from the supplied original Olist orders CSV archive and reconciled with `data/processed/` by the executed severity notebook. Shares are rounded independently. Direct database row-by-row reconciliation remains outside this notebook. Thresholds are fixed project business bands, not verified Olist service-level policies.

- Build one row per order; aggregate item records before joining. Audit geographical coordinates and purchase-time availability of all features.
- Keep DelayDays, IsLate, severity, actual delivery timestamps, final status and post-purchase events out of predictors; retain dates only as metadata where required.
- Compare a majority-class DummyClassifier, default Decision Tree and tuned Decision Tree. Use fold-local preprocessing and class weighting; tune using validation only.
- Retain stratified random and retrospective temporal experiments as descriptive benchmarks; use availability-aware temporal evaluation with mature purchase cohorts as the primary operational simulation. Report class counts, missing labels and distribution shifts; never use future labels at a simulated training cutoff.
- Report macro-F1, balanced accuracy, per-class precision/recall/F1/support, confusion matrix, one-vs-rest average precision and severe-delay recall; also report ordinal error (mean absolute class error) and majority baseline. Undefined metrics must be identified. No minimum score is promised.
- The three executed notebooks in [`data_mining/decision_tree/`](data_mining/decision_tree/README.md) replace the binary experiments, which remain in Git history. In the availability-aware December test, the selected tree achieved Macro F1 0.2502 and detected zero of 174 Severe Delay orders; it is not deployment evidence.

### K-means — RFM Customer Segmentation (Phong)

Use `customer_unique_id` and delivered purchases. Recency is days since the latest purchase as of 2018-01-01, Frequency is distinct delivered orders, and Monetary is delivered item price excluding freight (BRL). Evaluate frequency variation, scaling, outliers, candidate K values, silhouette, Davies–Bouldin, cluster stability and business interpretability. Final delivered status defines a retrospective cohort, not a live snapshot. Avoid claiming churn or future purchases from clusters alone.

## 10. Repository structure

``` text
Olist_DecisionSupport/
├── README.md
├── TASK_DECOMPOSITION.md
├── data/{raw,filtered,processed}/
├── notebook/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_filtering.ipynb
│   ├── 03_data_cleaning.ipynb
│   └── 04_data_validation.ipynb
├── docs/                    # Requirements, ERD, dictionary, mapping
├── sql/                     # Database DDL and validation
├── ssis/                    # ETL packages
├── ssas/                    # OLAP project
├── mdx/                     # Analytical queries
├── powerbi/                 # Power BI reports
├── excel/                   # PivotTable workbooks
├── data_mining/
│   ├── decision_tree/       # Three notebooks, minimal artifacts
│   └── kmeans/              # Three planned notebooks, minimal artifacts
├── backup/                  # Local only; do not commit .bak files
└── reports/                 # Audits and final report
```

This is the intended repository layout; create missing reporting directories only when needed. Keep generated files minimal, use relative paths and avoid redundant logs, caches and temporary files.

## 11. Getting started

1.  Download the nine source CSVs from Kaggle and extract them into `data/raw/`.
2.  Install Python dependencies: `python -m pip install pandas numpy matplotlib jupyter ipykernel scikit-learn`.
3.  Open the repository in VS Code, select a Python kernel and run notebooks 01–04 in order.
4.  Review validation reports and resolve blocking failures before loading SQL Server.
5.  On a fresh environment, execute SQL creation scripts 01–06, configure SSIS connections and run the three packages manually in dependency order. Validate the warehouse after loading. Alternatively, restore the verified warehouse backup to avoid rerunning ETL.
6.  Deploy and process the SSAS cube, then connect reporting clients and execute MDX queries.

Run the Decision Tree notebooks in numeric order to reproduce the measured multiclass results. Run K-means notebooks once implemented. SQL and SSIS completion is team-reported; SSAS deployment remains to be confirmed. Keep credentials, local connection settings and large generated datasets out of Git; share data through an agreed accessible location.

## 12. Team and progress

| Member      | Ownership                                                     |
|-------------|---------------------------------------------------------------|
| Viet | Data preparation, warehouse, SQL Server, SSIS, delivery delay severity classification |
| Phong       | SSAS, MDX, Power BI, Excel, clustering                        |
| Both        | Requirements approval, integration, insights, report and demo |

See [TASK_DECOMPOSITION.md](TASK_DECOMPOSITION.md) for the detailed checklist and acceptance criteria.

## 13. Limitations

Six months of purchase history cannot establish annual seasonality or year-over-year growth. The dataset does not provide reliable cost of goods, profit, inventory or actual payment timestamps. Review and geography quality issues require explicit validation. The multiclass target is highly imbalanced; splitting late orders into severity bands does not itself improve predictive performance. Label availability and temporal drift remain material limitations. The model is conditional on eventual eligible delivery and does not predict cancellation or non-delivery. SSAS deployment and the revised model results remain to be confirmed.
