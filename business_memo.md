# Business Memo: D2C Churn EDA Findings

**To:** VP of Growth, Director of Customer Experience  
**From:** Data Science Team  
**Date:** 2025-10-01  
**Subject:** Key churn drivers identified from customer behavior analysis

---

## Executive Summary

Analysis of 2,400 customers (snapshot date: 2025-09-30) reveals a **47% churn rate** over the next 60 days. Three behavioral signals dominate churn prediction: **order frequency, monetary value, and category diversity** — all significantly lower among churned customers. Demographically, acquisition channel and loyalty tier show statistically significant but weaker relationships.

---

## Key Findings

### 1. Behavioral Signals Are the Strongest Predictors
- **Frequency (180d):** Churned customers average 1 order vs 2 for retained (p < 0.0001)
- **Recency:** Churned customers last ordered 125 days ago (median) vs 32 days for retained
- **Category diversity:** Churned buy from 1 category vs 2 for retained

### 2. Demographics Matter but Are Secondary
- **Acquisition channel** (p = 0.009): Google Search has highest churn (54%), Instagram lowest (42%)
- **Loyalty tier** (p = 0.012): Silver customers churn most (50%), no tier assigned group churns least (36%)
- **City tier, age group, preferred category:** Weak associations, not actionable alone

### 3. Support Ticket Paradox
- Retained customers file **more** tickets (0.30 avg) than churned (0.15 avg). Tickets reflect engagement, not dissatisfaction. However, specific **issue types** (delayed delivery, damaged items) correlate with higher churn.

### 4. Return Rate Not a Clear Driver
- Churned customers have a higher return rate (7.6% vs 4.8%) but the difference is **not statistically significant** (p = 0.977).

---

## Recommended Actions

1. **Target one-order customers:** 1,791 customers placed only 1 order in the past 180 days. A re-engagement campaign with personalized product recommendations could reduce churn.
2. **High-recency alerts:** Flag customers with >60 days since last order (1,331 customers) for outreach.
3. **Channel-specific retention:** Google Search acquires higher-churn customers — consider adjusting bidding strategy or retargeting.
4. **Post-purchase experience:** Support tickets for "delayed delivery" (55% churn) and "damaged_item" (51%) — fix logistics issues before they cause churn.

---

## Data Quality Notes

- **loyalty_tier:** 57.8% missing — this may be informative (missing = no loyalty program), consider as "No Tier" category
- **skin_type:** 16.7% missing in customers table
- **rating:** 0.8% missing in orders
- No duplicate rows found in any table
- Post-snapshot orders exist (Oct-Nov 2025) — excluded from feature engineering to prevent leakage
