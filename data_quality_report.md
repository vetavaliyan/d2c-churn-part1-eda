# Data Quality Report

## 1. Dataset Sizes

| Dataset | Rows | Columns | Duplicates |
|---------|------|---------|------------|
| customers | 2,400 | 9 | 0 |
| orders | 10,009 | 10 | 0 |
| support_tickets | 1,921 | 8 | 0 |
| web_events_snapshot | 2,400 | 10 | 0 |
| churn_labels | 2,400 | 4 | 0 |
| intervention_history | 2,400 | 5 | 0 |
| rfm_modeling_snapshot | 2,400 | 29 | 0 |

## 2. Missing Values

| Dataset | Column | Missing | % Missing |
|---------|--------|---------|-----------|
| customers | loyalty_tier | 1,386 | 57.8% |
| customers | skin_type | 401 | 16.7% |
| orders | rating | 80 | 0.8% |
| rfm_modeling_snapshot | loyalty_tier | 1,386 | 57.8% |

**Recommendation:** `loyalty_tier` missing is informative — these customers likely have no tier assigned. Treat as "No Tier" category rather than impute. `skin_type` missing (16.7%) may be non-random; investigate if certain acquisition channels have higher missing rates. `rating` missing (80 rows, 0.8%) is negligible.

## 3. Duplicate-like Records

Orders table contains records with `_DUP` suffix in `order_id` (e.g., ORD000001_DUP). These are likely duplicate entries from the same order and should be deduplicated when aggregating order-level features.

## 4. Outliers

- **gross_amount:** Range ₹0–₹24,789.38. Values above ₹15,000 (top ~1%) are unusual for D2C cosmetics. Potential bulk orders or data entry errors. Check against quantity × unit price.
- **delivery_days:** Range 0–68. Values >30 days (top ~2%) may indicate logistics failures or rural addresses.
- **discount_pct:** Range 0–99%. Values >80% are loss-making and should be reviewed manually.
- **ticket_count_90d:** Maximum 12 tickets for some customers. Investigate systemic issue cases.
- **return_rate_180d:** Maximum 100% (all orders returned). These customers may be abusing return policy.

## 5. Invalid Values

- `signup_date` in customers: All dates are valid and pre-2025-09-30.
- `order_date` in orders: Contains rows dated **after** 2025-09-30 (in the target window). These must be excluded from feature engineering.
- `age_group` "55+": Valid, but small segment (87 customers).
- `city_tier`: All values are "Tier 1", "Tier 2", or "Tier 3" — valid.

## 6. Join Issues

- All 2,400 customer_ids in `customers` match to `churn_labels`.
- `orders` contains 156 customer_ids not in `customers` — these are pre-snapshot orphans. Feature aggregation per customer_id handles this.
- `support_tickets` has 1,921 unique customers (80% coverage). Customers with no tickets have null aggregations.
- `web_events_snapshot` covers all 2,400 customers.
