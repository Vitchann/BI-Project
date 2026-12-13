# Delivery Delay Severity Prediction using Multiclass Decision Tree

This experiment predicts an order's eventual delay severity from information expected at checkout. It uses delivered orders purchased from 2017-07-01 inclusive through 2018-01-01 exclusive. One row is one order. The bands are project business conventions, not official Olist service levels.

| Class | Name | Calendar DelayDays | Orders | Share |
|---:|---|---:|---:|---:|
| 0 | On Time | 0 | 27,580 | 93.51% |
| 1 | Minor Delay | 1–3 | 557 | 1.89% |
| 2 | Moderate Delay | 4–7 | 503 | 1.71% |
| 3 | Severe Delay | 8+ | 854 | 2.90% |

The 29,494 eligible orders and class counts were calculated again from `data/processed/`; they match the independently reported counts in the root README. Of 30,490 orders in the purchase cohort, 996 are ineligible. `DelayDays = max(0, actual delivery calendar date - estimated delivery calendar date)` matches the documented FactOrder rule. The notebooks do not change warehouse schema or ETL.

## Reproduce

Use Python 3.14 with pandas, NumPy, scikit-learn, matplotlib, joblib, nbformat, nbclient and ipykernel. The executed environment used Python 3.14.6, pandas 3.1.2, NumPy 2.5.5, scikit-learn 1.10.0, matplotlib 3.11.2, joblib 1.6.0, nbformat 5.11.1 and nbclient 0.11.0. Run `01_data_preparation.ipynb`, `02_model_training.ipynb`, and `03_model_evaluation.ipynb` in order with this directory as the working directory. Notebook 03 reruns notebook 02 to reconstruct all three selected configurations without extra model files. The saved notebook outputs are from complete executions.

The only generated artifacts are `dataset/delivery_delay_severity_dataset.csv`, `models/decision_tree.joblib`, and `results/model_metrics.csv`. The CSV metrics file has nine rows and includes all test metrics, per-class metrics and serialized 4×4 raw and normalized confusion matrices. The joblib file contains one E03-selected preprocessing and Decision Tree pipeline. Historical binary files were removed from this directory and remain available in Git history.

## Data and feature audit

Orders, customers, products, sellers and category translation have unique primary keys; order items have unique `(order_id, order_item_id)`. The checked foreign-key links have no gaps. Items are aggregated before joining orders. The highest-priced item represents product category, seller and dimensions; item ID breaks ties. One anomalous geographic ZIP centroid, `68275` at `(41.1462, -8.5779)`, is set missing before distance calculation. No eligible order is removed. The Haversine distance uses latitude, longitude, radians and a 6,371 km Earth radius and agrees with an independent spherical-cosine calculation. Maximum usable distance is 3,341 km.

The 19 features are purchase month, weekday, hour and weekend; customer and representative seller state; interstate indicator; ZIP-centroid distance; item and seller counts; representative product category; total product value, freight and weight; freight-to-product-value ratio; representative length, height and width; and estimated delivery days. `order_id`, purchase timestamp, actual delivery timestamp, `DelayDays` and `DelaySeverity` are metadata or targets, never feature inputs. Reviews, final order status, carrier timestamps and other post-purchase fields are excluded. A real deployment must confirm that seller assignment, freight, catalog attributes and promised date are frozen at checkout.

## Experimental settings and selection

| Setting | Train | Validation | Test | Interpretation |
|---|---:|---:|---:|---|
| E01 | 20,645 | 4,424 | 4,425 | Stratified random 70/15/15 retrospective benchmark; months mix across splits. |
| E02 | 12,215 | 4,478 | 12,801 | July–September / October / November–December temporal benchmark using eventual labels. |
| E03 | 10,632 | 4,443 | 5,513 | Labels observed by October 1 for train; October purchases observed by December 1 for validation; December purchases for test. |

At a November 1 validation cutoff, October has only **one** observed Severe Delay order. E03 therefore waits until December 1 to select a model from October outcomes, with 49 Severe Delay cases in validation. November purchases are excluded from E03 selection and test. This preserves label availability at model selection, though pending-order bias remains. Early E03 monthly CV folds have no Severe Delay examples, so E03 uses stratified two-fold CV within its already-observed training snapshot; its separate October validation checks temporal transfer. E01 uses stratified two-fold CV, and E02 uses expanding monthly folds.

A seeded 18-configuration search includes both `class_weight=None` and `balanced`, `criterion`, depth, leaf and split sizes, and `ccp_alpha`. Preprocessing is fit separately inside each fold. Macro F1 ranks configurations, with balanced accuracy and Severe Delay recall as tie breakers. E03 validation chooses the final pipeline between the default and tuned trees. It chose the **default Decision Tree** because its validation Macro F1 (0.2522) exceeded the tuned tree (0.2453). The saved model is fitted on E03 train only; no test score was used to choose it. The tuned E03 candidate had `criterion=gini`, `max_depth=5`, `min_samples_split=2`, `min_samples_leaf=1`, `class_weight=None`, and `ccp_alpha=0.0001`.

## Test results

| Setting | Model | Accuracy | Macro F1 | Balanced accuracy | Severe recall | Macro OvR AP | Macro OvR ROC-AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| E01 | Dummy | 0.9351 | 0.2416 | 0.2500 | 0 | 0.2500 | 0.5000 |
| E01 | Default tree | 0.8773 | 0.2713 | 0.2725 | 0.0938 | 0.2531 | 0.5242 |
| E01 | Tuned tree | 0.9290 | 0.2642 | 0.2626 | 0.0469 | 0.2691 | 0.5992 |
| E02 | Dummy | 0.8973 | 0.2365 | 0.2500 | 0 | 0.2500 | 0.5000 |
| E02 | Default tree | 0.8638 | 0.2504 | 0.2529 | 0.0226 | 0.2505 | 0.5036 |
| E02 | Tuned tree | 0.8956 | 0.2363 | 0.2495 | 0 | 0.2533 | 0.5114 |
| E03 | Dummy | 0.9254 | 0.2403 | 0.2500 | 0 | 0.2500 | 0.5000 |
| E03 | Default tree | 0.9180 | 0.2502 | 0.2543 | 0 | 0.2504 | 0.5023 |
| E03 | Tuned tree | 0.9245 | 0.2402 | 0.2498 | 0 | 0.2501 | 0.5009 |

Test class prevalence differs: E01 samples all months, E02 tests November–December, and E03 tests December only. Their scores must not be treated as directly comparable deployment estimates. The E03 selected tree detects **zero of 174** Severe Delay cases and predicts **173 of 174** as On Time. Its 4×4 confusion matrix is `[[5058,12,22,10],[123,1,0,0],[111,0,2,0],[173,0,1,0]]`. Its mean absolute class error is 0.1725; this low-looking value is dominated by On Time. The default tree strongly overfits the training data. Impurity feature importance and tree rules describe splits, not causal effects.

## Business interpretation and limits

If a future model proves reliable, predicted On Time could receive routine monitoring, Minor additional monitoring, Moderate prioritized logistics review, and Severe high-priority risk assessment. Underestimating Severe Delay risks missed intervention and delayed customer communication; false alarms consume operational capacity. Current results do **not** support deploying this model or using it to allocate logistics resources.

Class imbalance is extreme. At October 1, the 1,583 earlier orders still awaiting outcomes eventually include 82 Severe Delay cases, while the 10,632 observed-label train rows contain 80. This maturity bias and the monthly distribution shift limit E03. Longer fully matured histories, verified checkout snapshots, more Severe examples, regional evaluation and prospective testing are needed. No revenue, savings or ROI claim is made.
