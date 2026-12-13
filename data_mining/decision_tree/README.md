# Late delivery Decision Tree experiments

The three notebooks audit the processed Olist data, build an order-level dataset, and compare Decision Tree classifiers for purchases from July 1 through December 31, 2017. `IsLate=1` means the actual delivery calendar date is later than the estimated calendar date, consistent with the documented FactOrder rule. All 29,494 eligible delivered orders have unique IDs; 1,914 (6.49%) are late.

## Reproduce

Use Python 3.14 with pandas, NumPy, scikit-learn, matplotlib, joblib, nbformat, nbclient and ipykernel. The recorded run used Python 3.14.6, pandas 3.1.2, NumPy 2.5.5, scikit-learn 1.10.0, matplotlib 3.11.2, joblib 1.6.0, nbformat 5.11.1 and nbclient 0.11.0. Run `01_data_preparation.ipynb`, `02_model_training.ipynb`, and `03_model_evaluation.ipynb` in order with this directory as the working directory. Notebook 03 reruns notebook 02 to reconstruct deterministic selections. The saved outputs are from actual execution. Inputs are relative to the repository's `data/processed/` directory.

The only data and model artifacts are `dataset/late_delivery_dataset.csv`, `models/decision_tree.joblib`, and `results/model_metrics.csv`. The CSV contains one row per order, the final E03 pipeline holds preprocessing and classifier plus a selected `threshold_`, and the metrics CSV records all three models across all three settings.

## Data audit

Order items are aggregated before joining to orders. Product category, seller and dimensions come from the highest-priced item, with item ID breaking ties. The original Haversine calculation has the correct latitude/longitude order, radians and kilometer units. The processed geolocation reference contains one implausible ZIP centroid: ZIP 68275 at latitude 41.1462 and longitude -8.5779. It made two PA-to-SP orders appear 8,033 km apart. A broad Brazil bounding box marks this coordinate missing before distance calculation; both orders remain in the dataset. The corrected maximum is 3,341 km, and 163 orders lack usable distance. A spherical-cosine cross-check verifies the Haversine output. Label and item-sum reconciliation assertions pass.

Features are purchase month, weekday and hour; customer and representative seller state; ZIP-centroid distance; item and seller counts; representative product category; total item value and freight; total item weight; representative dimensions; estimated delivery days; interstate flag; and freight-to-product-value ratio. These are expected to be available from the checkout snapshot. Seller assignment, freight, product details and promised date must be verified in a real operational source. Order ID, purchase timestamp and `label_available_at` are metadata, never model inputs. Actual delivery, reviews, final status and delay days are excluded from features.

The six purchase months show material shift: the late rate is 2.79% in July, 4.18% in October, 12.40% in November and 7.46% in December. Median ZIP distance is broadly stable, while median estimated duration rises to 28 days in December from 23 days in August–November. At October 1, 1,583 earlier orders lacked an observed delivery outcome; 12.0% of them eventually proved late, compared with 2.09% of the mature subset. At November 1, 1,568 earlier orders lacked an observed outcome; 12.44% eventually proved late, versus 2.67% in the mature subset. This label-availability selection is a major source of bias.

## Experimental settings

| Setting | Train / validation / test | Test interpretation |
|---|---|---|
| E01 | Stratified random 70% / 15% / 15%, seed 42 | Retrospective benchmark; months are mixed, so it does not simulate forecasting. |
| E02 | July–September / October / November–December | Retrospective temporal test using eventual labels, some of which were unavailable at the simulated cutoff. |
| E03 | Same purchase periods as E02, with training labels observed before October 1 and validation labels observed before November 1 | Availability-aware temporal test; excludes pending orders from fitting and validation. |

The E01 test has 4,425 orders and 6.49% late deliveries. E02 and E03 share the same 12,801 November–December test orders and 10.27% late deliveries. E03 validation has only 20 late orders among 2,939 rows. A longer fully mature purchase cohort would reduce this selection effect, but this dataset has no earlier history sufficient to train on a comparably large mature cohort at the October cutoff. No future outcome is used for E03 training.

Each setting fits independent preprocessing inside two training CV folds. A seeded search tests 18 combinations of `max_depth`, `min_samples_leaf`, `min_samples_split`, `criterion`, `class_weight` and `ccp_alpha`. Mean late-class F1 chooses hyperparameters, with average precision as a tie breaker. A threshold from a fixed 0.05–0.95 grid is chosen on validation for the tuned tree. Dummy and default trees retain 0.50. The train-fitted model is preserved after threshold selection so its probability scale stays consistent. The test set is used only for the final evaluation. Only the E03 validation result chooses the saved operational candidate.

## Measured results

| Setting | Model | Threshold | Precision | Recall | F1 late | ROC-AUC | Average precision |
|---|---|---:|---:|---:|---:|---:|---:|
| E01 | Dummy | 0.50 | 0 | 0 | 0 | 0.500 | 0.065 |
| E01 | Default tree | 0.50 | 0.154 | 0.230 | 0.184 | 0.571 | 0.085 |
| E01 | Tuned tree | 0.65 | 0.151 | 0.512 | 0.233 | 0.696 | 0.150 |
| E02 | Dummy | 0.50 | 0 | 0 | 0 | 0.500 | 0.103 |
| E02 | Default tree | 0.50 | 0.118 | 0.043 | 0.063 | 0.503 | 0.103 |
| E02 | Tuned tree | 0.60 | 0.115 | 0.173 | 0.138 | 0.507 | 0.110 |
| E03 | Dummy | 0.50 | 0 | 0 | 0 | 0.500 | 0.103 |
| E03 | Default tree | 0.50 | 0.077 | 0.004 | 0.007 | 0.499 | 0.103 |
| E03 | Tuned tree | 0.85 | 0.038 | 0.002 | 0.003 | 0.494 | 0.102 |

See `results/model_metrics.csv` for accuracy, balanced accuracy, train F1, class prevalence and all confusion matrix counts. E01's higher scores are consistent with mixing calendar periods and a different test prevalence; they cannot be used as a forecast estimate. The E02/E03 tests are directly comparable because they share the same test rows. The default tree nearly memorizes each training set and generalizes poorly. The E03 tuned model has 2 true positives, 51 false positives and 1,313 false negatives. Its validation-selected threshold does not transfer to the later, higher-prevalence period. Distance, purchase month and estimated duration are prominent tree splits; impurity importance is descriptive, not causal.

## Decision and limitations

The single saved pipeline is the E03 tuned tree selected by E03 validation F1. Despite the improved audit and experimental controls, its test performance is not suitable for operational alerts or resource allocation. Operational deployment requires a later prospective and fully mature cohort, verified checkout-time feature snapshots, more stable validation positives, calibration and threshold review, and checks across regions and months. The current artifact is for reproducible analysis only.
