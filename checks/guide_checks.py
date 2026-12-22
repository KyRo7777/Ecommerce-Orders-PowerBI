"""Independent pandas check of every number in PROJECT_GUIDE.md (run from the repo root)."""
import json, os
import numpy as np, pandas as pd
from scipy import stats

D, R = 'data', 'checks/results'
os.makedirs(R, exist_ok=True)
TS = ['order_purchase_timestamp', 'order_approved_at', 'order_delivered_carrier_date', 'order_delivered_customer_date', 'order_estimated_delivery_date']
orders = pd.read_csv(f'{D}/olist_orders_dataset.csv', parse_dates=TS)
items = pd.read_csv(f'{D}/olist_order_items_dataset.csv')
pay = pd.read_csv(f'{D}/olist_order_payments_dataset.csv')
rev = pd.read_csv(f'{D}/olist_order_reviews_dataset.csv')
cust = pd.read_csv(f'{D}/olist_customers_dataset.csv')
prod = pd.read_csv(f'{D}/olist_products_dataset.csv')
sell = pd.read_csv(f'{D}/olist_sellers_dataset.csv')
tr = pd.read_csv(f'{D}/product_category_name_translation.csv')
geo = pd.read_csv(f'{D}/olist_geolocation_dataset.csv.gz')
V = {}
def put(k, v):
    V[k] = v.item() if hasattr(v, 'item') else v

for n, df in [('orders', orders), ('items', items), ('payments', pay), ('reviews', rev), ('customers', cust), ('products', prod), ('sellers', sell), ('translation', tr), ('geolocation', geo)]:
    put('rows_' + n, len(df))
put('geo_duplicate_rows', geo.duplicated().sum())
put('geo_zip_prefixes', geo.geolocation_zip_code_prefix.nunique())
put('orphan_items_order', (~items.order_id.isin(orders.order_id)).sum())
put('orphan_items_product', (~items.product_id.isin(prod.product_id)).sum())
put('orphan_items_seller', (~items.seller_id.isin(sell.seller_id)).sum())
put('orphan_orders_customer', (~orders.customer_id.isin(cust.customer_id)).sum())
put('orders_without_items', (~orders.order_id.isin(items.order_id)).sum())
put('orders_without_payment', (~orders.order_id.isin(pay.order_id)).sum())
put('orders_without_review', (~orders.order_id.isin(rev.order_id)).sum())
put('orders_with_2plus_reviews', (rev.groupby('order_id').size() > 1).sum())

# products: English category; untranslated Portuguese names are kept, blanks become "unknown"
prod = prod.merge(tr, on='product_category_name', how='left')
prod['category_en'] = prod.product_category_name_english.fillna(prod.product_category_name).fillna('unknown')
put('products_no_category', prod.product_category_name.isna().sum())
put('products_untranslated_category', (prod.product_category_name.notna() & prod.product_category_name_english.isna()).sum())
put('untranslated_categories', sorted(prod.loc[prod.product_category_name.notna() & prod.product_category_name_english.isna(), 'product_category_name'].unique().tolist()))
put('categories_en', prod.category_en.nunique())

# sales
put('revenue', items.price.sum()); put('freight', items.freight_value.sum())
put('orders', orders.order_id.nunique()); put('orders_with_items', items.order_id.nunique())
put('aov_all_orders', items.price.sum() / orders.order_id.nunique())
ov = items.groupby('order_id').price.sum()
put('aov_orders_with_items', ov.mean()); put('median_order_value', ov.median())
pv = pay.groupby('order_id').payment_value.sum()
put('payment_value_total', pay.payment_value.sum()); put('aov_payments', pv.mean()); put('median_order_payment', pv.median())
put('customers_unique', cust.customer_unique_id.nunique()); put('customer_ids', cust.customer_id.nunique())
oc = orders.merge(cust, on='customer_id')
cnt = oc.groupby('customer_unique_id').order_id.nunique()
put('repeat_customers', (cnt > 1).sum()); put('repeat_rate', (cnt > 1).mean())
put('status_counts', orders.order_status.value_counts().to_dict())
put('cancel_pct', orders.order_status.isin(['canceled', 'unavailable']).mean())

# months
orders['ym'] = orders.order_purchase_timestamp.dt.strftime('%Y-%m')
oi = items.merge(orders[['order_id', 'ym', 'customer_id']], on='order_id')
mo = orders.groupby('ym').order_id.nunique(); mr = oi.groupby('ym').price.sum()
pd.DataFrame({'orders': mo, 'revenue': mr}).to_csv(f'{R}/monthly.csv')
put('orders_2017_01', mo['2017-01']); put('orders_2017_11', mo['2017-11']); put('top_orders_month', mo.idxmax()); put('top_revenue_month', mr.idxmax())
m18 = mo[(mo.index >= '2018-01') & (mo.index <= '2018-08')]
put('orders_2018_janaug_min', m18.min()); put('orders_2018_janaug_max', m18.max())
r17 = mr[(mr.index >= '2017-01') & (mr.index <= '2017-08')].sum(); r18 = mr[(mr.index >= '2018-01') & (mr.index <= '2018-08')].sum()
put('rev_janaug_2017', r17); put('rev_janaug_2018', r18); put('rev_growth_x', r18 / r17)
put('orders_edge_months', mo[(mo.index < '2017-01') | (mo.index > '2018-08')].to_dict())
put('revenue_in_jan17_aug18', mr[(mr.index >= '2017-01') & (mr.index <= '2018-08')].sum())

# categories and states
oi = oi.merge(prod[['product_id', 'category_en']], on='product_id').merge(cust[['customer_id', 'customer_state', 'customer_city']], on='customer_id')
cat = oi.groupby('category_en').price.sum().sort_values(ascending=False)
cat.to_csv(f'{R}/category_revenue.csv')
put('top5_categories', {k: round(v, 2) for k, v in cat.head(5).items()}); put('category_sum_equals_revenue', bool(abs(cat.sum() - items.price.sum()) < 1e-6))
put('unknown_category_revenue', cat.get('unknown', 0))
stv = oi.groupby('customer_state').price.sum().sort_values(ascending=False)
stv.to_csv(f'{R}/state_revenue.csv')
put('share_SP', stv['SP'] / stv.sum()); put('share_SP_RJ_MG', stv[['SP', 'RJ', 'MG']].sum() / stv.sum())

# payments
ptc = pay.payment_type.value_counts(normalize=True)
put('payment_record_share', ptc.round(6).to_dict())
put('cc_avg_installments', pay.loc[pay.payment_type == 'credit_card', 'payment_installments'].mean())
first = pay.sort_values('payment_sequential').groupby('order_id').first()
put('order_first_type_share', first.payment_type.value_counts(normalize=True).round(6).to_dict())
mx = pay.groupby('order_id').payment_installments.max()
put('avg_max_installments_cc_orders', mx[first.payment_type == 'credit_card'].mean())
fan = items.merge(first[['payment_type']], left_on='order_id', right_index=True, how='left')
put('revenue_by_first_payment_type', fan.groupby(fan.payment_type.fillna('(none)')).price.sum().round(2).to_dict())

# delivery
o = orders.merge(cust[['customer_id', 'customer_state']], on='customer_id')
o['is_delivered'] = (o.order_status == 'delivered') & o.order_delivered_customer_date.notna()
put('delivered_status', (o.order_status == 'delivered').sum()); put('delivered_with_date', o.is_delivered.sum())
put('delivery_date_any_status', o.order_delivered_customer_date.notna().sum())
d = o[o.is_delivered].copy()
td = d.order_delivered_customer_date - d.order_purchase_timestamp
d['days'] = td.dt.days
put('avg_delivery_days', d.days.mean()); put('median_delivery_days', d.days.median()); put('avg_delivery_days_exact', (td.dt.total_seconds() / 86400).mean())
d['late'] = d.order_delivered_customer_date.dt.normalize() > d.order_estimated_delivery_date
put('late_orders', d.late.sum()); put('late_pct', d.late.mean())
put('late_pct_timestamp_rule', (d.order_delivered_customer_date > d.order_estimated_delivery_date).mean())
sd = d.groupby('customer_state').agg(days=('days', 'mean'), late=('late', 'mean'), n=('order_id', 'size')).sort_values('days')
sd.to_csv(f'{R}/state_delivery.csv')
put('days_by_state', sd.days.round(2).to_dict())
f = stats.f_oneway(*[g.days.values for _, g in d.groupby('customer_state')])
put('anova_F', f.statistic); put('anova_p', f.pvalue)

# reviews (one row per order = average score)
ro = rev.groupby('order_id').review_score.mean()
put('review_orders', len(ro)); put('avg_review_orders', ro.mean()); put('avg_review_rows', rev.review_score.mean())
put('review_dist_rows', rev.review_score.value_counts().sort_index().to_dict())
d = d.merge(ro.rename('score'), left_on='order_id', right_index=True, how='left')
late, ont = d.loc[d.late, 'score'].dropna(), d.loc[~d.late, 'score'].dropna()
put('review_late', late.mean()); put('review_ontime', ont.mean()); put('n_late_reviewed', len(late)); put('n_ontime_reviewed', len(ont))
w = stats.ttest_ind(late, ont, equal_var=False); put('welch_t', w.statistic); put('welch_p', w.pvalue)
put('late_1_2_star', (late <= 2).mean()); put('ontime_1_2_star', (ont <= 2).mean())

# sellers
sr = items.groupby('seller_id').price.sum().sort_values(ascending=False)
put('sellers_with_sales', len(sr))
for k in (309, 310):
    put(f'top{k}_sellers_share', sr.iloc[:k].sum() / sr.sum())
put('top10_sellers', sr.head(10).round(2).to_dict())

# spot-check orders
multi_items = items.groupby('order_id').size().idxmax(); multi_pay = pay.groupby('order_id').size().idxmax()
spot = {}
for oid in [orders.order_id.iloc[0], multi_items, multi_pay]:
    spot[oid] = {'items': int((items.order_id == oid).sum()), 'price': round(items.loc[items.order_id == oid, 'price'].sum(), 2),
                 'freight': round(items.loc[items.order_id == oid, 'freight_value'].sum(), 2), 'payment': round(pay.loc[pay.order_id == oid, 'payment_value'].sum(), 2),
                 'review': ro.get(oid), 'status': orders.loc[orders.order_id == oid, 'order_status'].iloc[0]}
put('spot_checks', spot)

json.dump(V, open(f'{R}/pandas_values.json', 'w'), indent=1, default=str)
print('WROTE', len(V))
