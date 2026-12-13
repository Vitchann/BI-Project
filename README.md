# Olist Decision Support System

A Business Intelligence (BI) and Decision Support System (DSS) for the Brazilian e-commerce marketplace, developed by **Phong and Viet** as an academic team project.

**Status:** Data preparation completed (team-reported); dimensional design drafted; Decision Tree experiment completed; other implementation work remains in progress.

## 1. Project overview

The project transforms transactional e-commerce data into an analytical warehouse, an OLAP cube, management reports and data mining models. Its purpose is to support evidence-based decisions about sales, customers, sellers, logistics and operations rather than merely visualize raw data.

### Business objectives

- Monitor sales performance and identify high-value product categories.
- Identify priority markets and customer purchasing patterns.
- Evaluate seller performance.
- Identify delivery delays and freight-charge patterns.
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
| Data mining      | Python, scikit-learn (Decision Tree implemented)                         |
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
    G --> K[Data mining]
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

Return NULL/N/A for undefined ratios or missing comparison periods. GMV is not Olist net revenue or profit. Freight is a recorded charge, not necessarily actual logistics cost. Define the late-delivery boundary consistently before implementation (proposed: compare calendar dates because the estimated date represents a promised day). Payment reporting uses purchase date as a proxy, not an actual payment timestamp. Repeat purchasing is limited to the observation window.

## 7. Data warehouse design

Proposed Kimball fact constellation with conformed dimensions, integer surrogate keys, retained business keys, SCD Type 1 and a reproducible full-load strategy.

| Fact        | Grain              | Unique business key         | Dimensions                              |
|-------------|--------------------|-----------------------------|-----------------------------------------|
| FactSales   | One order item     | OrderID + OrderItemID       | Date, Customer, Product, Seller, Status |
| FactOrder   | One order          | OrderID                     | Date roles, Customer, Status            |
| FactPayment | One payment record | OrderID + PaymentSequential | Purchase Date, Customer, Payment Type   |
| FactReview  | One review record  | ReviewID + OrderID (verify) | Purchase Date, Review Date, Customer    |

| Dimension / reference | Key attributes                                              |
|-----------------------|-------------------------------------------------------------|
| DimDate               | DateKey, date, year, quarter, month, day                    |
| DimCustomer           | CustomerKey, CustomerID, CustomerUniqueID, city, state, ZIP |
| DimProduct            | ProductKey, ProductID, category, physical attributes        |
| DimSeller             | SellerKey, SellerID, city, state, ZIP                       |
| DimOrderStatus        | StatusKey, StatusName                                       |
| DimPaymentType        | PaymentTypeKey, PaymentType                                 |
| RefGeography          | ZIP prefix, coordinates; ETL reference only                 |

Use role-playing date dimensions and cover all relevant event dates. Preserve source customer and seller city/state; use geography to enrich coordinates. Aggregate item values to order grain before loading FactOrder. Never join detailed facts directly to compute totals. Unknown dimension members must be distinguishable from valid records. Validate the review composite key before enforcing uniqueness.

## 8. ETL and OLAP

Planned SSIS packages: `00_Master_ETL`, `01_Load_Staging`, `02_Load_Dimensions`, `03_Load_Facts`, `04_Validate_DW`, `05_Process_Cube`.

Load nine staging tables, geographic reference and six dimensions before four facts. Reconcile row counts, keys, order status counts, product values, freight and payment values with processed sources. Re-running a full load must not duplicate data.

Build `OlistCube` with Sales, Order, Payment and Review measure groups. Configure date and geography hierarchies, distinct counts and calculated measures. Ratios and averages must be derived from additive numerators and appropriate denominators, not averages of averages. Validate all ten MDX queries against independent SQL results.

## 9. Reporting and data mining

Planned dashboard pages: Executive Sales Overview (BQ01–02), Customer & Market (BQ03–04), Seller Performance (BQ05), Logistics (BQ06–07), Operational Analytics (BQ08–10). Excel PivotTables provide interactive OLAP exploration.

| Proposed model | Objective                         | Evaluation                                                |
|----------------|-----------------------------------|-----------------------------------------------------------|
| K-means        | RFM customer segmentation         | Silhouette, cluster sizes, stability and interpretability |
| Decision Tree  | Late delivery risk classification | Precision, recall, F1, PR-AUC, confusion matrix           |

RFM uses customer_unique_id and delivered purchases. Check whether frequency has sufficient variation before accepting segmentation. The [Decision Tree experiments](data_mining/decision_tree/README.md) now audit geographic data and compare stratified random, retrospective temporal, and availability-aware temporal settings. The availability-aware tree remains unsuitable for deployment; see its measured results and limitations in the experiment README.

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
├── data_mining/{classification,clustering}/
└── reports/                 # Audits and final report
```

Directories beyond the existing preparation workspace are planned; create them as needed.

## 11. Getting started

1.  Download the nine source CSVs from Kaggle and extract them into `data/raw/`.
2.  Install Python dependencies: `python -m pip install pandas numpy matplotlib jupyter ipykernel scikit-learn`.
3.  Open the repository in VS Code, select a Python kernel and run notebooks 01–04 in order.
4.  Review validation reports and resolve blocking failures before loading SQL Server.
5.  Once implemented, execute SQL scripts in numeric order, configure SSIS connections and run the master package.
6.  Deploy and process the SSAS cube, then connect reporting clients and execute MDX queries.

SQL/SSIS/SSAS instructions are a planned workflow, not a claim that deployment artifacts already exist. Keep credentials, local connection settings and large generated datasets out of Git; share data through an agreed accessible location.

## 12. Team and progress

| Member      | Ownership                                                     |
|-------------|---------------------------------------------------------------|
| Viet | Data preparation, warehouse, SQL Server, SSIS, classification |
| Phong       | SSAS, MDX, Power BI, Excel, clustering                        |
| Both        | Requirements approval, integration, insights, report and demo |

See [TASK_DECOMPOSITION.md](TASK_DECOMPOSITION.md) for the detailed checklist and acceptance criteria.

## 13. Limitations

Six months of purchase history cannot establish annual seasonality or year-over-year growth. The dataset does not provide reliable cost of goods, profit, inventory or actual payment timestamps. Review and geography quality issues require explicit validation. Final physical schemas, tool versions and deployment results remain to be confirmed.
