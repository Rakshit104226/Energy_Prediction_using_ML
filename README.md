# Data analysis of the service sector in the Sylhet region: predicting energy consumption and electricity cost using machine learning

## Objective
To study electricity use in 30 service organizations and test whether monthly consumption (kWh) and cost (Tk) can be predicted from sector, employees, managers and daily customers.

## Data
Survey of 11 hotels, 6 hospitals, 6 banks, 4 diagnostic centres and 3 shopping malls. Organization names, timestamps and free-text answers are removed.

## Method
1. Data cleaning and quality checks
2. Exploratory analysis and charts
3. Ridge regression, K-nearest neighbours and random forest, compared with a baseline
4. Leave-One-Out cross-validation
5. K-means clustering (3 groups)

## Results (all 30 records, ridge regression)
| Target | R2 (log scale) | Median error |
|---|---|---|
| Electricity consumption | 0.65 | 48% |
| Electricity cost | 0.91 | 36% |

* Ridge had the lowest median error. Random forest had a lower mean absolute error, so it did better on large users.
* Without the 2 inconsistent records, consumption R2 rose to about 0.9.
* When consumption is known, Tk 10 per kWh estimates the bill with a median error of about 9% (flagged records excluded).
* Hospitals had the highest median bill, then shopping malls, diagnostic centres, hotels and banks.
* 28 of 30 organizations had no energy efficiency improvement plan.

## Limitations
The sample is small and self-reported, so the findings are exploratory. The models are not accurate enough for budgeting.

## How to run
    pip install pandas numpy matplotlib scikit-learn openpyxl jupyter
    jupyter notebook energy_prediction.ipynb

Then choose Run All. You can also upload the notebook and data file to Google Colab.

## Files
* `energy_prediction.ipynb` - analysis, models and results
* `sylhet_service_energy_data.xlsx` - anonymized data, sector summary and data dictionary
* `prepare_data.py` - creates the data file from the private raw survey
