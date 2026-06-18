import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import chi2_contingency, mannwhitneyu
import warnings
warnings.filterwarnings('ignore')

sns.set_style('whitegrid')
pd.set_option('display.max_columns', 50)

print('=== Loading Data ===')
customers = pd.read_csv('../data/customers.csv')
orders = pd.read_csv('../data/orders.csv')
tickets = pd.read_csv('../data/support_tickets.csv')
web = pd.read_csv('../data/web_events_snapshot.csv')
churn = pd.read_csv('../data/churn_labels.csv')
intervention = pd.read_csv('../data/intervention_history.csv')
rfm = pd.read_csv('../data/rfm_modeling_snapshot.csv')

print(f'customers:            {customers.shape}')
print(f'orders:               {orders.shape}')
print(f'support_tickets:      {tickets.shape}')
print(f'web_events_snapshot:  {web.shape}')
print(f'churn_labels:         {churn.shape}')
print(f'intervention_history: {intervention.shape}')
print(f'rfm_modeling_snapshot:{rfm.shape}')

print('\n=== Data Quality Report ===')
for df, name in [(customers,'customers'),(orders,'orders'),(tickets,'support_tickets'),
                  (web,'web_events_snapshot'),(churn,'churn_labels'),
                  (intervention,'intervention_history'),(rfm,'rfm_modeling_snapshot')]:
    rows = len(df)
    dups = df.duplicated().sum()
    nulls = df.isnull().sum()
    null_cols = nulls[nulls > 0]
    print(f'\n{name} ({rows} rows, {len(df.columns)} cols)')
    print(f'  Duplicates: {dups}')
    if len(null_cols):
        for col, v in null_cols.items():
            print(f'  Missing - {col}: {v} ({v/rows*100:.1f}%)')
    else:
        print(f'  Missing: None')

# Merge base for EDA
base = rfm.merge(intervention[['customer_id','last_campaign_received','manual_priority_bucket']], on='customer_id', how='left')
print(f'\nMerged base: {base.shape}')
print(f'Churn rate: {base["churn_next_60d"].mean()*100:.2f}%')
print(f'\nSplit distribution:\n{base["split"].value_counts()}')

print('\n=== Chart 1: Churn Distribution ===')
fig = make_subplots(rows=1, cols=2, specs=[[{'type':'domain'},{'type':'xy'}]],
                    subplot_titles=('Churn Rate', 'Churn by Split'))
churn_counts = base['churn_next_60d'].value_counts()
fig.add_trace(go.Pie(labels=['Stayed','Churned'], values=churn_counts.values,
                     hole=0.4, marker_colors=['#2ecc71','#e74c3c'],
                     textinfo='label+percent'), 1, 1)
split_churn = base.groupby('split')['churn_next_60d'].mean().reset_index()
fig.add_trace(go.Bar(x=split_churn['split'], y=split_churn['churn_next_60d']*100,
                     marker_color=['#3498db','#f39c12','#9b59b6']), 1, 2)
fig.update_yaxes(title_text='Churn Rate (%)', row=1, col=2)
fig.update_layout(title='Churn Distribution Overview', height=400, width=900)
fig.write_html('outputs/churn_distribution.html')
print('  Saved: outputs/churn_distribution.html')

print('\n=== Chart 2: Churn by Customer Attributes ===')
categorical_cols = ['city_tier','age_group','acquisition_channel','loyalty_tier',
                    'preferred_category','marketing_consent','manual_priority_bucket']
fig = make_subplots(rows=3, cols=3, subplot_titles=categorical_cols[:9],
                    specs=[[{'type':'bar'},{'type':'bar'},{'type':'bar'}],
                           [{'type':'bar'},{'type':'bar'},{'type':'bar'}],
                           [{'type':'bar'},{'type':'bar'},{'type':'bar'}]])
for i, col in enumerate(categorical_cols[:9]):
    if col not in base.columns:
        continue
    grp = base.groupby(col)['churn_next_60d'].mean().sort_values().reset_index()
    row, col_pos = i // 3 + 1, i % 3 + 1
    grp['pct'] = (grp['churn_next_60d'] * 100).round(1)
    fig.add_trace(go.Bar(x=grp[col], y=grp['churn_next_60d']*100,
                         marker_color='#3498db', showlegend=False,
                         text=grp['pct'].apply(lambda x: f'{x:.1f}%')),
                  row=row, col=col_pos)
    fig.update_xaxes(title_text='', row=row, col=col_pos, tickangle=30)
    fig.update_yaxes(title_text='Churn Rate (%)', row=row, col=col_pos)
fig.update_layout(title='Churn Rate by Customer Attributes', height=800, width=1100)
fig.write_html('outputs/churn_by_attributes.html')
print('  Saved: outputs/churn_by_attributes.html')

print('\n=== Chart 3: Behavioral Distributions ===')
behavior_cols = ['recency_days','frequency_180d','monetary_180d','sessions_30d',
                 'product_views_30d','cart_adds_30d','abandoned_carts_30d',
                 'email_opens_30d','last_visit_days_ago']
fig = make_subplots(rows=3, cols=3, subplot_titles=behavior_cols)
for i, col in enumerate(behavior_cols):
    row, col_pos = i // 3 + 1, i % 3 + 1
    for churn_val, color, label in [(0, '#2ecc71', 'Stayed'), (1, '#e74c3c', 'Churned')]:
        data = base[base['churn_next_60d']==churn_val][col].dropna()
        fig.add_trace(go.Box(y=data, name=label, marker_color=color,
                            showlegend=(i==0), legendgroup=label),
                      row=row, col=col_pos)
    fig.update_yaxes(title_text=col, row=row, col=col_pos)
fig.update_layout(title='Behavioral Feature Distributions by Churn',
                  height=900, width=1200)
fig.write_html('outputs/behavioral_distributions.html')
print('  Saved: outputs/behavioral_distributions.html')

print('\n=== Chart 4: Correlation with Churn ===')
numeric_cols = ['recency_days','frequency_180d','monetary_180d','return_rate_180d',
    'avg_discount_pct_180d','avg_rating_180d','category_diversity_180d',
    'ticket_count_90d','negative_ticket_rate_90d','avg_resolution_hours_90d',
    'days_since_signup','sessions_30d','product_views_30d','cart_adds_30d',
    'wishlist_adds_30d','abandoned_carts_30d','email_opens_30d','campaign_clicks_30d',
    'last_visit_days_ago']
corr = base[numeric_cols + ['churn_next_60d']].corr()['churn_next_60d'].sort_values()
fig = go.Figure(go.Bar(
    x=corr.values, y=corr.index,
    orientation='h',
    marker_color=['#e74c3c' if v > 0 else '#2ecc71' for v in corr.values]))
fig.add_vline(x=0, line_width=1, line_color='black')
fig.update_layout(title='Correlation of Features with Churn',
                  xaxis_title='Correlation with churn_next_60d',
                  height=600, width=900)
fig.write_html('outputs/correlation_with_churn.html')
print('  Saved: outputs/correlation_with_churn.html')

print('\n=== Chart 5: Order-level Metrics ===')
orders['order_date'] = pd.to_datetime(orders['order_date'])
pre_snapshot_orders = orders[orders['order_date'] < '2025-09-30'].copy()
ord_churn = pre_snapshot_orders.merge(churn[['customer_id','churn_next_60d']], on='customer_id', how='left')

fig = make_subplots(rows=1, cols=3,
                    subplot_titles=('Return Rate by Churn','Discount % by Churn','Avg Rating by Churn'))
return_rate = ord_churn.groupby('churn_next_60d')['returned'].mean()*100
fig.add_trace(go.Bar(x=['Stayed','Churned'], y=return_rate.values,
                     marker_color=['#2ecc71','#e74c3c'],
                     text=return_rate.apply(lambda x: f'{x:.1f}%')), 1, 1)
disc = ord_churn.groupby('churn_next_60d')['discount_pct'].mean()*100
fig.add_trace(go.Bar(x=['Stayed','Churned'], y=disc.values,
                     marker_color=['#2ecc71','#e74c3c'],
                     text=disc.apply(lambda x: f'{x:.1f}%')), 1, 2)
rating = ord_churn.groupby('churn_next_60d')['rating'].mean()
fig.add_trace(go.Bar(x=['Stayed','Churned'], y=rating.values,
                     marker_color=['#2ecc71','#e74c3c'],
                     text=rating.apply(lambda x: f'{x:.2f}')), 1, 3)
fig.update_layout(title='Order-level Metrics by Churn Status', height=400, width=1000)
fig.write_html('outputs/order_metrics_by_churn.html')
print('  Saved: outputs/order_metrics_by_churn.html')

print('\n=== Chart 6: Support Ticket Analysis ===')
tickets['ticket_date'] = pd.to_datetime(tickets['ticket_date'])
pre_tickets = tickets[tickets['ticket_date'] < '2025-09-30'].copy()
tix_churn = pre_tickets.merge(churn[['customer_id','churn_next_60d']], on='customer_id', how='left')

fig = make_subplots(rows=1, cols=2, specs=[[{'type':'bar'},{'type':'bar'}]],
                    subplot_titles=('Churn Rate by Issue Type','Churn Rate by Support Channel'))
issue_churn = tix_churn.groupby('issue_type')['churn_next_60d'].mean().sort_values()
fig.add_trace(go.Bar(x=issue_churn.values*100, y=issue_churn.index, orientation='h',
                     marker_color='#e74c3c',
                     text=issue_churn.apply(lambda x: f'{x*100:.1f}%')), 1, 1)
chan_churn = tix_churn.groupby('support_channel')['churn_next_60d'].mean().sort_values()
fig.add_trace(go.Bar(x=chan_churn.values*100, y=chan_churn.index, orientation='h',
                     marker_color='#3498db',
                     text=chan_churn.apply(lambda x: f'{x*100:.1f}%')), 1, 2)
fig.update_layout(title='Support Ticket Churn Analysis', height=450, width=1000)
fig.write_html('outputs/support_ticket_churn.html')
print('  Saved: outputs/support_ticket_churn.html')

print('\n=== Hypothesis Testing ===')
# H1: Loyalty tier
loyalty_filled = base['loyalty_tier'].fillna('Unknown')
ct = pd.crosstab(loyalty_filled, base['churn_next_60d'])
_, p_h1, _, _ = chi2_contingency(ct)
print(f'H1: Lower loyalty tier = higher churn (p={p_h1:.6f})')

# H2: Acquisition channel
ct = pd.crosstab(base['acquisition_channel'], base['churn_next_60d'])
_, p_h2, _, _ = chi2_contingency(ct)
print(f'H2: Acquisition channel influences churn (p={p_h2:.6f})')

# H3: Recency
stayed_r = base[base['churn_next_60d']==0]['recency_days']
churned_r = base[base['churn_next_60d']==1]['recency_days']
_, p_h3 = mannwhitneyu(stayed_r, churned_r, alternative='two-sided')
print(f'H3: Churned customers have higher recency (p={p_h3:.6f}, median stayed={stayed_r.median()}d, churned={churned_r.median()}d)')

# H4: Frequency
stayed_f = base[base['churn_next_60d']==0]['frequency_180d']
churned_f = base[base['churn_next_60d']==1]['frequency_180d']
_, p_h4 = mannwhitneyu(stayed_f, churned_f, alternative='two-sided')
print(f'H4: Churned customers have lower frequency (p={p_h4:.6f}, median stayed={stayed_f.median()}, churned={churned_f.median()})')

# H5: Support tickets
stayed_t = base[base['churn_next_60d']==0]['ticket_count_90d']
churned_t = base[base['churn_next_60d']==1]['ticket_count_90d']
_, p_h5 = mannwhitneyu(stayed_t, churned_t, alternative='two-sided')
print(f'H5: Higher tickets = higher churn (p={p_h5:.6f}, mean stayed={stayed_t.mean():.2f}, churned={churned_t.mean():.2f})')

# H6: Campaign clicks
stayed_c = base[base['churn_next_60d']==0]['campaign_clicks_30d']
churned_c = base[base['churn_next_60d']==1]['campaign_clicks_30d']
_, p_h6 = mannwhitneyu(stayed_c, churned_c, alternative='two-sided')
print(f'H6: Campaign engagement reduces churn (p={p_h6:.6f}, mean stayed={stayed_c.mean():.2f}, churned={churned_c.mean():.2f})')

# H7: Return rate
stayed_ret = base[base['churn_next_60d']==0]['return_rate_180d']
churned_ret = base[base['churn_next_60d']==1]['return_rate_180d']
_, p_h7 = mannwhitneyu(stayed_ret, churned_ret, alternative='two-sided')
print(f'H7: High return rate drives churn (p={p_h7:.6f}, mean stayed={stayed_ret.mean():.3f}, churned={churned_ret.mean():.3f})')

print('\n=== Key Insights ===')
insights = []
insights.append(f'Overall churn rate: {base["churn_next_60d"].mean()*100:.1f}% ({base["churn_next_60d"].sum()} of {len(base)} customers)')
insights.append(f'Highest churn by loyalty tier: {base.groupby(loyalty_filled)["churn_next_60d"].mean().idxmax()}')
insights.append(f'Highest churn by channel: {base.groupby("acquisition_channel")["churn_next_60d"].mean().idxmax()}')
insights.append(f'Top 3 features correlated with churn: {corr.head(3).index.tolist()}')
insights.append(f'Churned ticket rate: {churned_t.mean():.1f} vs stayed: {stayed_t.mean():.1f}')
insights.append(f'Churned return rate: {churned_ret.mean()*100:.1f}% vs stayed: {stayed_ret.mean()*100:.1f}%')

for i, ins in enumerate(insights, 1):
    print(f'{i}. {ins}')

with open('outputs/key_insights.txt', 'w') as f:
    f.write('KEY INSIGHTS FROM EDA\n')
    f.write('='*50+'\n')
    for ins in insights:
        f.write(f'{ins}\n')

print('\nAll outputs saved to outputs/ folder.')
