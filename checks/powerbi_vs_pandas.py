"""Recompute every Found value of the Power BI Tests page with pandas and compare.

Reads checks/results/powerbi_found.csv (the Tests table queried from the live
Power BI model) and writes checks/results/powerbi_vs_pandas.csv.
Run from the repo root: python checks/powerbi_vs_pandas.py
"""
import os
import numpy as np, pandas as pd
from scipy import stats

D, R = 'data', 'checks/results'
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

prod = prod.merge(tr, on='product_category_name', how='left')
prod['category_en'] = prod.product_category_name_english.fillna(prod.product_category_name).fillna('unknown').str.replace('_', ' ')
pay['payment_type'] = pay.payment_type.str.replace('_', ' ')
orders['ym'] = orders.order_purchase_timestamp.dt.strftime('%Y-%m')
o = orders.merge(cust, on='customer_id')
o['delivered'] = (o.order_status == 'delivered') & o.order_delivered_customer_date.notna()
o['days'] = (o.order_delivered_customer_date - o.order_purchase_timestamp).dt.days
o['late'] = o.delivered & (o.order_delivered_customer_date.dt.normalize() > o.order_estimated_delivery_date.dt.normalize())
o['status'] = np.where(~o.delivered, 'Not delivered', np.where(o.late, 'Late', 'On time'))
ro = rev.groupby('order_id').review_score.mean()
o['score'] = o.order_id.map(ro)
d = o[o.delivered]
oi = items.merge(o[['order_id', 'ym', 'customer_state']], on='order_id').merge(prod[['product_id', 'category_en']], on='product_id')
revenue = items.price.sum()
mo = orders.groupby('ym').order_id.nunique()
mr = oi.groupby('ym').price.sum()
first = pay.sort_values('payment_sequential').groupby('order_id').payment_type.first()
late_s, on_s = d.loc[d.late, 'score'].dropna(), d.loc[~d.late, 'score'].dropna()
t = stats.ttest_ind(late_s, on_s, equal_var=False).statistic
f = stats.f_oneway(*[g.days.values for _, g in d.groupby('customer_state')]).statistic
sd = d.groupby('customer_state').days.mean()
sr = items.groupby('seller_id').price.sum().sort_values(ascending=False)
cnt = o.groupby('customer_unique_id').order_id.nunique()
ov = items.groupby('order_id').price.sum()
share = lambda col, v: (pay[col] == v).mean() * 100
spot = lambda oid, what: {'rev': items.loc[items.order_id == oid, 'price'].sum(), 'pay': pay.loc[pay.order_id == oid, 'payment_value'].sum(), 'review': ro[oid]}[what]
A, B, C = 'e481f51cbdc54678b7cc49136f2d6af7', '8272b63d03f5f79c56e9e4120aec44ef', 'fa65dad1b0e818e3ccc5cb0e39231352'
m18 = mo[(mo.index >= '2018-01') & (mo.index <= '2018-08')]
cat = lambda c: oi.loc[oi.category_en == c, 'price'].sum() / 1e6
stv = oi.groupby('customer_state').price.sum()

P = [len(orders), len(items), len(pay), len(rev), len(cust), len(prod), len(sell), len(tr), len(geo) / 1e6, geo.duplicated().sum(),
     prod.product_category_name.isna().sum(), (prod.category_en == 'unknown').sum(), orders.order_delivered_customer_date.isna().mean() * 100,
     mo[(mo.index < '2017-01') | (mo.index > '2018-08')].max(),
     revenue / 1e6, orders.order_id.nunique(),
     items.assign(t=items.order_id.map(first)).groupby('t', dropna=False).price.sum().sum() - revenue,
     oi.groupby('category_en').price.sum().sum() - revenue,
     o.delivered.sum(),
     spot(A, 'rev'), spot(A, 'pay'), spot(A, 'review'), spot(B, 'rev'), spot(B, 'pay'), spot(B, 'review'), spot(C, 'rev'), spot(C, 'pay'), spot(C, 'review'),
     late_s.mean(), on_s.mean(), int(abs(t) > 3.29), sd['SP'], sd['RR'], int(f > 3),
     items.freight_value.sum() / 1e6, revenue / orders.order_id.nunique(), revenue / items.order_id.nunique(), ov.median(),
     mo['2017-01'], m18.min(), m18.max(),
     mr[(mr.index >= '2018-01') & (mr.index <= '2018-08')].sum() / mr[(mr.index >= '2017-01') & (mr.index <= '2017-08')].sum(),
     int(mo.idxmax() == '2017-11'), mo['2017-11'],
     cat('health beauty'), cat('watches gifts'), cat('bed bath table'), cat('sports leisure'), cat('computers accessories'),
     stv['SP'] / revenue * 100, stv[['SP', 'RJ', 'MG']].sum() / revenue * 100,
     share('payment_type', 'credit card'), pay.loc[pay.payment_type == 'credit card', 'payment_installments'].mean(),
     share('payment_type', 'boleto'), share('payment_type', 'voucher'),
     (cnt > 1).mean() * 100, d.days.mean(), d.days.median(), d.late.mean() * 100,
     int(sd[['AM', 'AP', 'RR']].round().between(26, 29).all()),
     (late_s <= 2).mean() * 100, (on_s <= 2).mean() * 100, sr.iloc[:309].sum() / revenue * 100,
     orders.order_status.isin(['canceled', 'unavailable']).mean() * 100]
assert len(P) == 64

pbi = pd.read_csv(f'{R}/powerbi_found.csv', encoding='utf-8-sig').set_index('id').sort_index()
out = pd.DataFrame({'powerbi': pbi.found.astype(float).values, 'pandas': [float(x) for x in P]}, index=pbi.index)
out['diff'] = out.powerbi - out.pandas
# Currency (fixed decimal) columns keep 4 decimal places in the model, so money ratios agree to 1e-4.
money = {'T15', 'T35', 'T36', 'T37', 'T45', 'T46', 'T47', 'T48', 'T49'}
out['tolerance'] = [1e-4 if i in money else 1e-6 for i in out.index]
out['equal'] = out['diff'].abs() <= out.tolerance
out.to_csv(f'{R}/powerbi_vs_pandas.csv')
print(out.to_string())
print(f"\n{int(out.equal.sum())} of {len(out)} Power BI values equal pandas; largest gap {out['diff'].abs().max():.2e}")
cc = pay[pay.payment_type == 'credit card']
print(f"Extra: credit-card payments with more than 1 installment: {(cc.payment_installments > 1).mean():.1%}")
