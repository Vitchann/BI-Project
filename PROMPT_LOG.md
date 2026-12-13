# Prompt log

## Decision tree implementation request

English rendering of the user's Vietnamese request: Implement the complete late delivery Decision Tree data mining section using `data/processed/` and purchases from July through December 2017. Create and execute three notebooks for order level data preparation, temporal training and tuning, and test evaluation; save one final dataset, one fitted pipeline, and one metrics CSV. Prevent leakage from post purchase information, compare a dummy and default tree, document measured results and business limitations, keep unrelated SQL, SSIS, warehouse, SSAS, Power BI, and K-means work untouched, update project documentation, and make four focused local commits without pushing or merging.

## Decision tree audit and improvement request

English rendering of the user's Vietnamese request: Audit the existing late delivery Decision Tree work, including FactOrder label consistency, order grain, joins, missing values, outliers, Haversine distance and the approximately 8,033 km maximum, feature availability, monthly distribution shift and label availability bias. Compare E01 stratified random 70/15/15, E02 retrospective temporal July–September / October / November–December, and E03 availability-aware temporal splits. Use only Dummy and Decision Tree models; test class weight, depth, leaf and split sizes, criterion and cost-complexity pruning; consider checkout-time business features. Fit preprocessing within each training split, choose a threshold on validation, keep test for final evaluation, report full classification metrics and honest limitations, save one E03-selected pipeline and one metrics CSV, update existing notebooks and documentation, rerun the notebooks, and create one focused local commit without pushing or merging.
