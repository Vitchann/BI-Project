# TASK DECOMPOSITION

## Olist Business Intelligence & Decision Support System

**Thành viên:** Việt và Phong.

**Dataset:** Brazilian E-Commerce Public Dataset by Olist.

**Data Scope:** 01/07/2017 – 31/12/2017.

**Development Branch:** dev.

**Ngày cập nhật:** 14/12/2026.

## 1. Task Management Rules

Quy ước trạng thái:

- [x] Completed: Đã hoàn thành.
- [ ] Pending: Chưa hoàn thành hoặc chưa được xác nhận.
- In Progress: Đang thực hiện.
- Drafted: Đã có bản nháp, cần rà soát.
- N/A: Không thuộc phạm vi dự án.

Các nhiệm vụ chỉ được đánh dấu Completed khi có kết quả thực hiện hoặc xác nhận từ thành viên phụ trách.

## 2. Team Responsibilities

| Member | Main Responsibilities |
|---|---|
| Việt | Data Preparation, Data Warehouse, SQL Server, SSIS, Validation, Decision Tree |
| Phong | SSAS, MDX, Power BI, Excel, K-means |
| Both | Business Requirements, Integration, Final Report, Presentation |

## 3. Việt — Data Engineering and Decision Tree

### Phase V01 — Data Preparation

- [x] V01 — Data Understanding.
- [x] V02 — Data Filtering.
- [x] V03 — Data Cleaning.
- [x] V04 — Data Validation.
- [x] V05 — Development Environment Setup.

| ID | Deliverable | Dependency |
|---|---|---|
| V01 | 01_data_understanding.ipynb | None |
| V02 | 02_data_filtering.ipynb | V01 |
| V03 | 03_data_cleaning.ipynb | V02 |
| V04 | 04_data_validation.ipynb, Processed CSV | V03 |
| V05 | SQL Server, SSMS, Visual Studio, Python Environment | None |

### Phase V02 — Data Warehouse Design

- [x] V06 — Thiết kế Galaxy Schema.
- [ ] V07 — Hoàn thiện Data Dictionary.
- [ ] V08 — Hoàn thiện Source-to-Target Mapping.

| ID | Deliverable | Status |
|---|---|---|
| V06 | Galaxy Schema, Fact Grain, Business Key, Surrogate Key | Completed |
| V07 | docs/warehouse/data_dictionary.md | Drafted |
| V08 | docs/warehouse/source_to_target_mapping.md | Drafted |

### Phase V03 — SQL Server Implementation

- [x] V09 — Khởi tạo Olist_Staging và Olist_DW.
- [x] V10 — Tạo chín bảng Staging và bốn bảng trung gian Fact.
- [x] V11 — Tạo RefGeography.
- [x] V12 — Tạo sáu Dimension Tables.
- [x] V13 — Tạo bốn Fact Tables.
- [x] V14 — Khởi tạo DimDate và Unknown Members.

| ID | Deliverable |
|---|---|
| V09 | 01_create_databases.sql |
| V10 | 02_create_staging_tables.sql |
| V11 | 03_create_reference_tables.sql |
| V12 | 04_create_dimension_tables.sql |
| V13 | 05_create_fact_tables.sql |
| V14 | 06_seed_dimensions.sql |

### Phase V04 — SSIS ETL Implementation

- [x] V15 — Implement Load Staging Package.
- [x] V16 — Implement Load Dimensions Package.
- [x] V17 — Implement Load Facts Package.

V18 — Master ETL Orchestration: N/A.

| ID | Package | Status |
|---|---|---|
| V15 | 01_Load_Staging.dtsx | Completed |
| V16 | 02_Load_Dimensions.dtsx | Completed |
| V17 | 03_Load_Facts.dtsx | Completed |
| V18 | Master ETL Package | Out of Scope |

#### Package 01 Checklist

- [x] Configure Flat File Connection Managers.
- [x] Configure OLE DB Connection Manager.
- [x] Implement SQL_TruncateStaging.
- [x] Implement SEQ_LoadStaging.
- [x] Load StgCustomers.
- [x] Load StgGeolocation.
- [x] Load StgOrders.
- [x] Load StgOrderItems.
- [x] Load StgOrderPayments.
- [x] Load StgOrderReviews.
- [x] Load StgProducts.
- [x] Load StgSellers.
- [x] Load StgCategoryTranslation.
- [x] Implement SQL_ValidateStaging.
- [x] Execute and Test Package.

#### Package 02 Checklist

- [x] Configure OLE DB Connection Managers.
- [x] Implement RefGeography Data Flow.
- [x] Implement DimCustomer Data Flow.
- [x] Implement DimSeller Data Flow.
- [x] Implement DimProduct Data Flow.
- [x] Implement DimOrderStatus Data Flow.
- [x] Implement DimPaymentType Data Flow.
- [x] Configure Lookup Transformation.
- [x] Configure SCD Type 1.
- [x] Implement Dimension Validation.
- [x] Execute and Test Package.

#### Package 03 Checklist

- [x] Implement FactSales Sequence Container.
- [x] Implement FactOrder Sequence Container.
- [x] Implement FactPayment Sequence Container.
- [x] Implement FactReview Sequence Container.
- [x] Configure Fact Loading Tables.
- [x] Configure Lookup Transformation.
- [x] Configure Derived Column Transformation.
- [x] Implement Transactional Fact Publishing.
- [x] Implement Fact Validation.
- [x] Execute and Test Package.

### Phase V05 — Data Warehouse Validation and Backup

- [x] V19 — Validate Data Warehouse.
- [x] V20 — Backup Data Warehouse and Prepare Handover.
- [x] V26 — Re-execute all SSIS Packages.
- [x] V27 — Execute Final Warehouse Validation Script.
- [x] V28 — Create and Verify Final Database Backup.
- [x] V29 — Verify Backup Exclusion from Git.
- [ ] V30 — Finalize Git Commit and Push.
- [ ] V31 — Confirm Warehouse Handover.

| ID | Deliverable | Status |
|---|---|---|
| V19 | Warehouse Reconciliation | Completed |
| V20 | Olist_DW.bak và Restore Instructions | Completed |
| V26 | Successful SSIS Package Rerun | Completed |
| V27 | 07_validate_data_warehouse.sql | Completed |
| V28 | RESTORE VERIFYONLY WITH CHECKSUM | Completed |
| V29 | Git Ignore Verification | Completed |
| V30 | Final Git Commit and Push | Pending |
| V31 | Warehouse Handover Confirmation | Pending |

#### Validation Results

| Fact Table | Source Rows | DW Rows | Result |
|---|---:|---:|---|
| FactSales | 34.555 | 34.555 | PASS |
| FactOrder | 30.490 | 30.490 | PASS |
| FactPayment | 32.001 | 32.001 | PASS |
| FactReview | 30.448 | 30.448 | PASS |
| Total | 127.494 | 127.494 | PASS |

#### Business Metrics

| Metric | Expected/Validated Value |
|---|---:|
| Total Orders | 30.490 |
| Delivered Orders | 29.495 |
| GMV | 4.005.750,10 BRL |
| Delivery Eligible Orders | 29.494 |
| On-time Orders | 27.580 |
| Late Orders | 1.914 |
| Ineligible Orders | 996 |
| Late Delivery Rate | 6,49% |

#### Backup Verification

- [x] Tạo bản Backup mới sau khi chạy lại ETL.
- [x] Thực hiện RESTORE VERIFYONLY.
- [x] Sử dụng CHECKSUM.
- [x] Nhận kết quả Backup hợp lệ.
- [x] Xác nhận không có file .bak đang được Git theo dõi.
- [ ] Bàn giao file Backup.
- [ ] Xác nhận Restore thành công trên máy Phong.

### Phase V06 — Preliminary Decision Tree Experiments

- [x] V21 — Chuẩn bị Dataset phân loại mức độ giao trễ.
- [x] V22 — Huấn luyện Multiclass Decision Tree.
- [x] V23 — Đánh giá mô hình phân loại.
- [x] V24 — Phân tích kết quả và xác định hạn chế.
- [ ] V25 — Hoàn thiện Technical Report phần Data Engineering và Decision Tree.

| ID | Deliverable | Status |
|---|---|---|
| V21 | 01_data_preparation.ipynb | Completed |
| V22 | 02_model_training.ipynb | Completed |
| V23 | 03_model_evaluation.ipynb | Completed |
| V24 | Preliminary Findings and Conditional Recommendations | Completed |
| V25 | Technical Report | Pending |

#### Preliminary Model Checklist

- [x] Xác định biến mục tiêu Binary Classification.
- [x] Thực hiện Binary Decision Tree Experiment.
- [x] Xác định bốn lớp Delivery Delay Severity.
- [x] Chuẩn bị 29.494 đơn hàng đủ điều kiện.
- [x] Xây dựng 19 Purchase-time Features.
- [x] Kiểm soát Data Leakage.
- [x] Implement DummyClassifier.
- [x] Implement Default Decision Tree.
- [x] Implement Tuned Decision Tree.
- [x] Thực hiện E01 — Stratified Random Split.
- [x] Thực hiện E02 — Retrospective Temporal Split.
- [x] Thực hiện E03 — Availability-aware Temporal Split.
- [x] Evaluate Accuracy và Macro-F1.
- [x] Evaluate Per-class Metrics.
- [x] Evaluate Severe Delay Recall.
- [x] Phân tích Class Imbalance.
- [x] Xác định hạn chế của mô hình.

#### Preliminary Findings

Mô hình được lựa chọn đạt Accuracy 91,80%, Macro-F1 0,2502 và không phát hiện được đơn nào trong 174 đơn giao trễ nghiêm trọng trên E03 Test Set.

Kết quả được ghi nhận là một thực nghiệm hoàn thành, nhưng không đáp ứng yêu cầu triển khai cảnh báo giao hàng trễ.

Không sử dụng mô hình này làm Final Model nếu chưa có đánh giá bổ sung.

### Phase V07 — Extended Decision Tree Experiments

**Research Topic:**

Decision Tree-Based Delivery Risk Prediction at Different Order Lifecycle Stages.

#### Experiment Preparation

- [ ] V32 — Extended Exploratory Data Analysis.
- [ ] V33 — Xác định Prediction Stages.
- [ ] V34 — Xây dựng Common Eligible Cohort.
- [ ] V35 — Kiểm tra Feature Availability.
- [ ] V36 — Extended Feature Engineering.
- [ ] V37 — Historical Seller Performance.
- [ ] V38 — Xây dựng Binary, Multiclass và Regression Targets.
- [ ] V39 — Thiết lập Availability-aware Temporal Evaluation.

| ID | Deliverable |
|---|---|
| V32 | EDA Results |
| V33 | Prediction Stage Definitions |
| V34 | Common Evaluation Cohort |
| V35 | Feature Availability Audit |
| V36 | Extended Feature Dataset |
| V37 | Historical Seller Features |
| V38 | Target Definitions |
| V39 | Train/Validation/Test Protocol |

#### Experiment Execution

- [ ] V40 — EXP01: Binary Classification tại Order Purchase.
- [ ] V41 — EXP02: Binary Classification tại Order Approval.
- [ ] V42 — EXP03: Binary Classification tại Carrier Handover.
- [ ] V43 — EXP04: Multiclass Classification tại Order Purchase.
- [ ] V44 — EXP05: Multiclass Classification tại Order Approval.
- [ ] V45 — EXP06: Multiclass Classification tại Carrier Handover.
- [ ] V46 — EXP07: Regression tại Order Purchase.
- [ ] V47 — EXP08: Regression tại Order Approval.
- [ ] V48 — EXP09: Regression tại Carrier Handover.

| Experiment | Method | Stage | Status |
|---|---|---|---|
| EXP01 | Binary Classification | Purchase | Pending |
| EXP02 | Binary Classification | Approval | Pending |
| EXP03 | Binary Classification | Handover | Pending |
| EXP04 | Multiclass Classification | Purchase | Pending |
| EXP05 | Multiclass Classification | Approval | Pending |
| EXP06 | Multiclass Classification | Handover | Pending |
| EXP07 | Regression | Purchase | Pending |
| EXP08 | Regression | Approval | Pending |
| EXP09 | Regression | Handover | Pending |

Mỗi Experiment so sánh Dummy Model, Default Decision Tree và Tuned Decision Tree.

#### Model Evaluation and Selection

- [ ] V49 — Classification Model Evaluation.
- [ ] V50 — Regression Model Evaluation.
- [ ] V51 — Prediction Stage Comparison.
- [ ] V52 — Feature Importance Analysis.
- [ ] V53 — Decision Tree Visualization.
- [ ] V54 — Error Analysis.
- [ ] V55 — Final Model and Business Problem Selection.
- [ ] V56 — Final Business Recommendations.
- [ ] V57 — Update Decision Tree Documentation.

#### Definition of Done

- Các Prediction Stage được xác định rõ.
- Feature chỉ sử dụng thông tin khả dụng tại Prediction Time.
- Historical Feature không sử dụng dữ liệu tương lai.
- Không sử dụng Test Set để tinh chỉnh Hyperparameter.
- Các Prediction Stage được so sánh trên Common Eligible Cohort.
- Các đơn đã quá hạn trước Prediction Time được phân tích riêng.
- Báo cáo đầy đủ kết quả của chín Experimental Scenarios.
- Classification Models được đánh giá bằng Macro-F1, Balanced Accuracy, Per-class Recall và Average Precision.
- Regression Models được đánh giá bằng MAE, RMSE và R².
- Kết quả Regression được chuyển đổi sang Delivery Risk để đánh giá bổ sung.
- Final Model được lựa chọn dựa trên kết quả thực nghiệm và Business Value.
- Báo cáo trung thực nếu không có mô hình đáp ứng yêu cầu.
- Không thay đổi Data Warehouse, SQL Script hoặc SSIS nếu không có yêu cầu nghiệp vụ mới.

## 4. Phong — Business Intelligence and K-means

Tiến độ của các nhiệm vụ dưới đây chưa được xác nhận. Trạng thái Pending không đồng nghĩa với việc thành viên chưa thực hiện.

### Phase P01 — Environment and Business Requirements

- [ ] P01 — Development Environment Setup.
- [ ] P02 — Review Business Questions.
- [ ] P03 — Define KPIs.
- [ ] P04 — Dashboard Wireframe Design.

| ID | Deliverable | Dependency |
|---|---|---|
| P01 | SQL Server, SSMS, Visual Studio, SSAS Multidimensional | None |
| P02 | business_questions.md | J01 |
| P03 | kpi_dictionary.md | P02 |
| P04 | Dashboard Wireframe | P02, P03 |

### Phase P02 — K-means Customer Segmentation

- [ ] P05 — RFM Feature Engineering.
- [ ] P06 — Clustering Data Preparation.
- [ ] P07 — Optimal K Selection.
- [ ] P08 — K-means Training.
- [ ] P09 — Customer Segment Profiling.
- [ ] P10 — Business Recommendations.

| ID | Deliverable | Dependency |
|---|---|---|
| P05 | Customer-level RFM Dataset | V04 |
| P06 | Scaled Dataset và Outlier Policy | P05 |
| P07 | Elbow và Silhouette Analysis | P06 |
| P08 | Trained K-means Model | P07 |
| P09 | Cluster Profiles | P08 |
| P10 | Customer Segment Strategies | P09 |

### Phase P03 — SSAS Multidimensional

- [ ] P11 — Restore Data Warehouse.
- [ ] P12 — Initialize SSAS Project.
- [ ] P13 — Configure Data Source.
- [ ] P14 — Create Data Source View.
- [ ] P15 — Configure Dimensions.
- [ ] P16 — Configure Hierarchies.
- [ ] P17 — Build OLAP Cube.
- [ ] P18 — Configure Measure Groups.
- [ ] P19 — Implement Calculated Measures and KPIs.
- [ ] P20 — Deploy and Process Cube.

| ID | Deliverable | Dependency |
|---|---|---|
| P11 | Restored Olist_DW | V20, P01 |
| P12 | SSAS Multidimensional Project | P01 |
| P13 | Data Source Connection | P11, P12 |
| P14 | Data Source View | P13 |
| P15 | SSAS Dimensions | P14 |
| P16 | Dimension Hierarchies | P15 |
| P17 | OlistCube | P15 |
| P18 | Four Measure Groups | P17 |
| P19 | Calculated Measures and KPIs | P18, J03 |
| P20 | Deployed and Processed Cube | P16, P19 |

### Phase P04 — MDX Queries

- [ ] P21 — Implement MDX Queries.

Chi tiết:

- [ ] BQ01 — Sales Trend Analysis.
- [ ] BQ02 — Product Category Analysis.
- [ ] BQ03 — Geographical Market Analysis.
- [ ] BQ04 — Customer Behavior Analysis.
- [ ] BQ05 — Seller Performance Analysis.
- [ ] BQ06 — Delivery Performance Analysis.
- [ ] BQ07 — Freight Analysis.
- [ ] BQ08 — Customer Satisfaction Analysis.
- [ ] BQ09 — Payment Behavior Analysis.
- [ ] BQ10 — Order Cancellation Analysis.

### Phase P05 — Power BI Reporting

- [ ] P22 — Develop Power BI Dashboard.

Dashboard Checklist:

- [ ] Executive Sales Overview.
- [ ] Customer and Market Analysis.
- [ ] Seller Performance.
- [ ] Logistics Performance.
- [ ] Operational Analytics.
- [ ] Dashboard Filters and Interactions.
- [ ] KPI Validation.
- [ ] Dashboard Testing.

### Phase P06 — Excel OLAP Analysis

- [ ] P23 — Develop Excel OLAP Analysis.

Checklist:

- [ ] Connect Excel to SSAS Cube.
- [ ] Create PivotTables.
- [ ] Create PivotCharts.
- [ ] Implement Dimension Filters.
- [ ] Analyze Business Questions.
- [ ] Validate Results.

### Phase P07 — Business Interpretation and Documentation

- [ ] P24 — Interpret Business Results.
- [ ] P25 — Complete BI and Clustering Documentation.

| ID | Deliverable | Dependency |
|---|---|---|
| P24 | Business Insights and Recommendations | P21–P23 |
| P25 | Technical Report | P10, P24 |

### Definition of Done

- Restore Data Warehouse thành công.
- SSAS Cube được Deploy và Process thành công.
- Measure Group tuân thủ Fact Grain.
- Toàn bộ mười Business Questions được trả lời.
- MDX Results được đối soát với SQL Reference Queries.
- Power BI và Excel kết nối đúng Analytical Data Source.
- RFM sử dụng customer_unique_id và Delivered Orders.
- K-means được đánh giá bằng các Clustering Metrics phù hợp.
- Customer Segments có khả năng diễn giải nghiệp vụ.
- Business Recommendations dựa trên kết quả thực tế.

## 5. Joint Tasks

- [x] J01 — Thống nhất mười Business Questions.
- [ ] J02 — Phê duyệt chính thức Data Warehouse Schema và Documentation.
- [ ] J03 — Phê duyệt KPI Definitions.
- [ ] J04 — System Integration.
- [ ] J05 — System End-to-End Testing.
- [ ] J06 — Consolidate Business Recommendations.
- [ ] J07 — Final Report.
- [ ] J08 — Presentation Slides.
- [ ] J09 — Demo Video nếu được yêu cầu.
- [ ] J10 — Final Submission.

| ID | Dependency | Status |
|---|---|---|
| J01 | Business Requirements | Completed |
| J02 | V06–V08 | Pending |
| J03 | P03, J01 | Pending |
| J04 | V31, V55, P09, P20 | Pending |
| J05 | J04, P21–P23 | Pending |
| J06 | V56, P10, P24 | Pending |
| J07 | V25, P25, J05, J06 | Pending |
| J08 | J07 | Pending |
| J09 | J05 | Pending |
| J10 | J07, J08, J09 nếu cần | Pending |

Lưu ý: ETL End-to-End Rerun đã hoàn thành. System End-to-End Testing vẫn chưa hoàn thành vì cần tích hợp SSAS, Reporting và Data Mining.

## 6. Parallel Execution Plan

| Phase | Việt | Phong |
|---|---|---|
| Phase 01 | Data Preparation — Completed | Environment Setup |
| Phase 02 | Data Warehouse — Completed | Business Requirements |
| Phase 03 | SQL Server và SSIS — Completed | RFM Feature Engineering |
| Phase 04 | Validation và Backup — Completed | Warehouse Restore |
| Phase 05 | Warehouse Documentation và Git | SSAS Cube |
| Phase 06 | Extended Decision Tree Experiments | MDX, Power BI, Excel |
| Phase 07 | Final Model Evaluation | K-means Evaluation |
| Phase 08 | Engineering and Mining Report | BI and Clustering Report |
| Phase 09 | System Integration and Validation | System Integration and Validation |
| Phase 10 | Final Report, Presentation, Demo | Final Report, Presentation, Demo |

Hai thành viên có thể thực hiện song song Decision Tree, SSAS và K-means mà không cần thay đổi Data Warehouse đã triển khai.

## 7. Repository Ownership

| Path | Owner |
|---|---|
| data/ | Both, Việt duy trì Processed Data |
| notebook/ | Việt |
| docs/warehouse/ | Việt |
| sql/ | Việt |
| ssis/ | Việt |
| docs/business/ | Phong |
| ssas/ | Phong |
| mdx/ | Phong |
| powerbi/ | Phong |
| excel/ | Phong |
| data_mining/decision_tree/ | Việt |
| data_mining/kmeans/ | Phong |
| reports/ | Both |
| README.md | Both |
| TASK_DECOMPOSITION.md | Both |
| PROMPT_LOG.md | Both |

## 8. Warehouse Handover Checklist

- [x] Processed Dataset.
- [x] Data Validation Results.
- [x] Implemented Galaxy Schema.
- [x] SQL Scripts 01–07.
- [x] Three SSIS Packages.
- [x] ETL End-to-End Rerun.
- [x] Data Warehouse Reconciliation.
- [x] Expected Table Row Counts.
- [x] Final Database Backup.
- [x] Backup Verification.
- [x] Backup Exclusion from Git Tracking.
- [ ] Approved ERD Documentation.
- [ ] Final Data Dictionary.
- [ ] Final Source-to-Target Mapping.
- [ ] Final Git Commit and Push.
- [ ] Warehouse Backup Delivery.
- [ ] Successful Restore Confirmation.

## 9. Git Finalization Checklist

- [x] Kiểm tra Branch hiện tại.
- [x] Kiểm tra Git Commit History.
- [x] Kiểm tra Backup không được Git theo dõi.
- [ ] Hoàn thiện nội dung README.md.
- [ ] Hoàn thiện nội dung TASK_DECOMPOSITION.md.
- [ ] Rà soát Warehouse Documentation.
- [ ] Commit thay đổi cuối cùng của SSIS.
- [ ] Commit Warehouse Documentation.
- [ ] Commit Project Documentation.
- [ ] Push Branch dev.
- [ ] Xác nhận Remote Repository đã đồng bộ.

## 10. Current Progress

### Việt

| Work Package | Status |
|---|---|
| Data Preparation | Completed |
| Data Warehouse Design | Completed |
| SQL Server Implementation | Completed |
| SSIS Implementation | Completed |
| ETL End-to-End Rerun | Completed |
| Warehouse Validation | Completed |
| Database Backup | Completed |
| Backup Verification | Completed |
| Preliminary Decision Tree Experiments | Completed |
| Warehouse Documentation | Pending Review |
| Git Finalization | Pending |
| Warehouse Handover | Pending Confirmation |
| Extended Decision Tree Experiments | Pending |
| Final Technical Report | Pending |

### Phong

| Work Package | Status |
|---|---|
| Environment Setup | Unconfirmed |
| Warehouse Restore | Unconfirmed |
| SSAS Cube | Unconfirmed |
| MDX Queries | Unconfirmed |
| Power BI | Unconfirmed |
| Excel OLAP | Unconfirmed |
| K-means | Unconfirmed |

### Project Progress Summary

| Owner | Completed | Applicable Tasks | Progress |
|---|---:|---:|---:|
| Việt | 25 | 56 | 44,64% |
| Phong | 0 confirmed | 25 | Unconfirmed |
| Both | 1 | 10 | 10,00% |
| Total | 26 confirmed | 91 | 28,57% confirmed |

V18 không được tính vì Master ETL không thuộc phạm vi dự án.

Các Subtask trong Checklist không được tính thêm vào tổng Task để tránh trùng lặp.

Tỷ lệ tiến độ giảm so với phiên bản trước do bổ sung Extended Decision Tree Experiments. Điều này không có nghĩa là các công việc đã hoàn thành bị mất hoặc phải thực hiện lại.

## 11. Immediate Next Steps

### Việt

1. Hoàn thiện README.md và TASK_DECOMPOSITION.md.
2. Rà soát Data Dictionary và Source-to-Target Mapping.
3. Final Git Commit and Push.
4. Bàn giao Olist_DW.bak cho Phong.
5. Thực hiện Extended Decision Tree Experiments.
6. Lựa chọn bài toán và mô hình cuối cùng.
7. Hoàn thiện Technical Report.

### Phong

1. Xác nhận tiến độ hiện tại.
2. Restore Olist_DW.bak.
3. Kiểm tra Data Warehouse Row Counts.
4. Xây dựng SSAS Multidimensional Cube.
5. Hoàn thiện MDX Queries.
6. Xây dựng Power BI Dashboard.
7. Xây dựng Excel OLAP Analysis.
8. Hoàn thiện K-means.
9. Hoàn thiện Technical Report.

### Both

1. System Integration.
2. Final Validation.
3. Business Recommendations.
4. Final Report.
5. Presentation and Demo.
6. Final Submission.