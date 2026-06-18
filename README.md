# Part 1: Data Audit, EDA & Business Understanding

## Files
- `eda_audit.ipynb` — Main notebook with data loading, quality report, EDA, 7 hypotheses, 6 charts
- `data_quality_report.md` — Missing values, duplicates, outliers, invalid values, join issues
- `business_memo.md` — Findings summary for business stakeholders
- `requirements.txt` — Dependencies

## Charts (in `outputs/`)
1. `churn_distribution.html` — Overall churn rate (47%) + split by train/val/test
2. `churn_by_attributes.html` — Churn rate across city tier, age, channel, loyalty tier, etc.
3. `behavioral_distributions.html` — Box plots comparing stayed vs churned across 9 features
4. `correlation_with_churn.html` — Ranked bar chart of feature correlations
5. `order_metrics_by_churn.html` — Return rate, discount %, avg rating by churn status
6. `support_ticket_churn.html` — Churn rate by issue type and support channel

## Setup

1. Place the dataset in a `data/` folder at the same level as this repo:
   ```
   parent/
   ├── data/              ← CSV files here
   └── part1-eda/         ← this repo
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the notebook:
   ```bash
   jupyter notebook eda_audit.ipynb
   ```
   Or execute via CLI:
   ```bash
   jupyter nbconvert --to notebook --execute --inplace eda_audit.ipynb
   ```
