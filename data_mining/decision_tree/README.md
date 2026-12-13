# Late delivery decision tree

This experiment predicts whether an order will arrive after its estimated **calendar date** using information available when the order is placed. The input is the processed Olist CSV data for purchases from July 1 through December 31, 2017. Only delivered orders with valid purchase, actual delivery, and estimated delivery dates are eligible. The output dataset has 29,494 orders, of which 1,914 (6.49%) are late.

## Reproduce

From the repository root, install Python 3.14 and `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `joblib`, `nbformat`, `nbclient`, `ipykernel`, and Jupyter. The recorded run used Python 3.14.6, pandas 3.1.2, NumPy 2.5.5, scikit-learn 1.10.0, matplotlib 3.11.2, joblib 1.6.0, nbformat 5.11.1, and nbclient 0.11.0. Open the three notebooks in this directory and run them in numeric order, with this directory as the working directory. Their saved outputs are from an actual complete run.

Notebook 01 profiles source quality, filters eligible orders, aggregates items before joining, creates features and the label, and saves `dataset/late_delivery_dataset.csv`. Notebook 02 uses monthly expanding temporal folds, October validation, and the November–December holdout to select and save one fitted preprocessing and tree pipeline at `models/decision_tree.joblib`. Notebook 03 compares the dummy, default, and selected trees on the holdout and saves `results/model_metrics.csv`.

## Feature and timing rules

The dataset has one row per order. The model features are purchase month, weekday and hour; customer state; representative seller state; customer to seller ZIP centroid distance; item count; seller count; representative product category; total item value and freight; total item weight; representative product dimensions; and estimated delivery days. The representative item is the highest priced item, with item ID breaking ties. This rule also selects the seller and category. Distance is approximate and unavailable ZIP coordinates are imputed within each training fold.

`order_id`, `purchase_at`, and `label_available_at` are metadata, never model inputs. The actual delivery timestamp is used only to calculate the label and its availability date. No review score, final order status, delay days, or post purchase timestamp enters the feature pipeline. Training through September includes only outcomes observed before October 1; the October validation includes only outcomes observed before November 1; the final July–October fit uses that same November 1 label cutoff. Test orders are November–December purchases. The maturity cutoff excludes long deliveries and therefore changes the class mix.

## Findings and use

The November–December test set has 12,801 orders and 10.27% late deliveries. The selected tree uses `class_weight=balanced`, `criterion=gini`, `max_depth=4`, `min_samples_leaf=1`, and `min_samples_split=2`. Its late class F1 is 0.059 and average precision is 0.100, below the 0.103 late prevalence baseline for average precision. It flags 62 late orders, misses 1,253, and creates 735 false alerts. The default tree strongly overfits the training data. Distance has the highest impurity importance, which is descriptive and does not establish cause.

These results do not support operational deployment. The tree and its rules can still demonstrate an alert workflow: risk scores could rank orders for monitoring, while false alerts and misses determine staffing and customer impact. Validate on later periods, revisit label maturity and prediction timing, check calibration and regional performance, and choose an alert threshold from future validation data before using scores in logistics planning or customer service.
