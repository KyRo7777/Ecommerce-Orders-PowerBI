# E-commerce Orders Dashboard (Power BI)

An interactive Power BI report on about 100,000 orders from the Olist Brazilian marketplace (Sep 2016 to Oct 2018). It covers sales, customers and payments, delivery and reviews, and sellers. Every number on it is a live DAX measure, and a Tests page checks each value in the project guide against the model.

![Sales overview](images/1_sales_overview.png)

## Gallery

<table>
  <tr>
    <td width="50%" valign="top"><a href="images/2_customers_payments.png"><img src="images/2_customers_payments.png" alt="Customers & payments"></a><br><b>Customers & payments</b><br>Payment types, installments, repeat buying, top cities</td>
    <td width="50%" valign="top"><a href="images/3_delivery_satisfaction.png"><img src="images/3_delivery_satisfaction.png" alt="Delivery & satisfaction"></a><br><b>Delivery & satisfaction</b><br>Delivery days and late share by state; reviews for late vs on-time orders</td>
  </tr>
  <tr>
    <td width="50%" valign="top"><a href="images/4_sellers.png"><img src="images/4_sellers.png" alt="Sellers"></a><br><b>Sellers</b><br>Top sellers, sellers by state, revenue vs review, Pareto curve</td>
    <td width="50%" valign="top"><a href="images/5_category_detail.png"><img src="images/5_category_detail.png" alt="Category detail"></a><br><b>Category detail</b><br>Drill-through page, here for <i>health beauty</i></td>
  </tr>
  <tr>
    <td colspan="2" align="center"><a href="images/6_seller_detail.png"><img src="images/6_seller_detail.png" alt="Seller detail" width="50%"></a><br><b>Seller detail</b><br>Drill-through page, here for the top seller</td>
  </tr>
</table>

Click any picture to open it at full size. The Tests page is shown under [Checks](#checks).

## Key findings

1. **Size.** R$13.59 M of item revenue plus R$2.25 M freight, from 99,441 orders and 96,096 real customers. The average order is R$136.68 over all orders (R$137.75 over the 98,666 orders that have items); the median is R$86.90, so a few large orders pull the mean up.
2. **Fast growth.** 800 orders in January 2017, 6,167 to 7,269 a month in 2018. Revenue for January to August grew 2.37 times from 2017 to 2018. Black Friday month (November 2017) is the top month with 7,544 orders.
3. **Top categories.** health beauty R$1.26 M, watches gifts R$1.21 M, bed bath table R$1.04 M, sports leisure R$0.99 M, computers accessories R$0.91 M.
4. **Geography is concentrated.** São Paulo state is 38.3% of revenue; SP, RJ and MG together are 63.4%.
5. **Payments.** Credit card is 73.9% of payment records (3.5 installments on average; 66.9% of card payments are split), boleto 19.0%, voucher 5.6%.
6. **Almost nobody comes back.** Only 2,997 of 96,096 customers (3.1%) ordered more than once.
7. **Delivery.** 12.1 days on average (median 10); 6.8% arrive after the estimated date. SP gets orders in 8.3 days; AM, AP and RR wait 26 to 29 days.
8. **Late deliveries hurt reviews.** Late orders average 2.27 stars against 4.29 for on-time ones (Welch t = -100.7, p ≈ 0). 62.4% of late orders get 1 or 2 stars, against 9.2% of on-time orders.
9. **Seller concentration.** The top 10% of sellers (309 of 3,095) earn 67.5% of revenue. Only 1.2% of orders are cancelled or unavailable.

### Recommendations

1. **Fix late deliveries first.** It is the biggest lever on reviews. Pad delivery estimates for the northern and north-eastern states, and score sellers on on-time dispatch.
2. **Build retention.** With 3.1% repeat customers, a post-purchase email, loyalty points and a second-order coupon have a lot of room to work.
3. **Plan for Black Friday.** Stock, carrier capacity and support staff for November.
4. **Grow outside São Paulo.** Regional marketing and warehouses in RJ, MG and the South would cut delivery days and spread revenue.
5. **Protect key sellers.** A seller-success programme for the top 10% (two thirds of revenue), and quality monitoring for sellers with low reviews.

## Deliverables

| File | What it is |
|---|---|
| [`Ecommerce_Dashboard.pbix`](Ecommerce_Dashboard.pbix) | The report with its data: 4 main pages, 2 drill-through pages and a Tests page |
| [`Ecommerce_Dashboard.pbip`](Ecommerce_Dashboard.pbip) | The same report as a Power BI project, readable in git |
| [`Ecommerce_Dashboard.SemanticModel/`](Ecommerce_Dashboard.SemanticModel/definition) | Model in TMDL: 14 tables, 9 relationships, 41 measures, Power Query steps |
| [`Ecommerce_Dashboard.Report/`](Ecommerce_Dashboard.Report/definition) | Report pages and visuals in PBIR, plus the "Late delivery story" bookmark |
| [`checks/`](checks) | Independent pandas checks and their results |
| [`images/`](images) | Screenshots of every page |
| [`PROJECT_GUIDE.md`](PROJECT_GUIDE.md) | The project guide this report was built from |
| [`DATA_PROFILE.md`](DATA_PROFILE.md) | Column profile of the 9 data files |
| [`data/`](data) | The Olist CSV files |

### Report pages

| Page | Visuals |
|---|---|
| Sales overview | Revenue, orders, AOV and customer cards; monthly revenue and orders combo chart; top 10 categories; revenue by state |
| Customers & payments | Payment type shares (a bar chart rather than the guide's donut, so the 1.5% debit card share stays readable); installments histogram; one-time vs repeat customers; top 12 cities |
| Delivery & satisfaction | Delivery days by state; late % by state; review score late vs on time; review distribution; 1-2 star share |
| Sellers | Top 15 sellers; sellers by state; revenue vs review scatter (sellers with 30+ orders); Pareto of seller revenue |
| Category detail, Seller detail | Drill-through pages (right-click a category or seller bar, then Drill through) |
| Tests | Guide value, expected, live Found value, difference, result and note for 64 checks |

Every main page has slicers for purchase date, customer state, category and payment type.

## Pipeline

```mermaid
flowchart LR
    A[9 Olist CSV files<br/>data/] --> B[Power Query<br/>clean types, English categories,<br/>delivery and late flags,<br/>one row per order]
    B --> C[Star schema<br/>order_items fact<br/>+ 5 dimensions]
    C --> D[41 DAX measures]
    D --> E[4 report pages<br/>+ 2 drill-through pages]
    D --> F[Tests page<br/>64 guide checks]
    A --> G[pandas checks<br/>checks/]
    G -. same values .-> F
```

**Model.** `order_items` is the fact table. It links to `products`, `sellers` and `orders` (many to one); `orders` links to `customers` and `Calendar`. The order-level `payments_order` and `reviews_order` tables link one to one with `orders`, so payments never fan out the revenue. The raw `payments` and `reviews` tables sit beside them for record-level counts. The order to item link filters both ways so that category and seller slicers also filter orders, reviews and payments.

## Checks

[![Tests page](images/7_tests.png)](images/7_tests.png)

- **Tests page (in Power BI): 60 of 64 guide values match.** The 4 differences are the guide's own mistakes:
  - The reviews file has **99,224** rows, not 99,225.
  - With the guide's own AOV measure (revenue over all 99,441 orders), AOV is **R$136.68**, not R$138. R$138 only holds over the 98,666 orders that have items (R$137.75).
  - The guide says the edge months hold "a handful" of orders. **October 2016 has 324.**
  - The guide says 2018 months run "about 6,500-7,200" orders. The quietest month, June 2018, had **6,167**.
- **Other guide details that needed care:**
  - To give the guide's late-delivery denominator of 96,470, *Is Delivered* has to mean status "delivered" **and** a delivery date (status alone gives 96,478).
  - Two Portuguese categories (13 products) have no English name. A plain merge would turn them into "unknown" (623 products, not 610), so they keep their Portuguese name.
  - The 6.8% late rate compares dates; comparing timestamps would give 8.1%.
  - Payment shares are shares of payment records. By order (first payment), credit card is 76.9% and voucher only 1.6%.
- **pandas against Power BI: all 64 Found values agree** (`checks/powerbi_vs_pandas.py`). Money values agree to 4 decimals, because fixed-decimal currency columns keep 4 decimal places; the rest agree to 6 decimals.
- **Guide numbers with pandas** (`checks/guide_checks.py`): every number in the guide, recomputed from the raw CSV files (`checks/results/pandas_values.json`).
- **Drill-through** tested from both bar charts: *health beauty* gives R$1.26 M, 8,836 orders and 4.18 stars, and the top seller gives R$229.47 K and 1,132 orders, the same as pandas.

## How to open

1. Install [Power BI Desktop](https://powerbi.microsoft.com/desktop) (Windows).
2. Open `Ecommerce_Dashboard.pbix`. The data is inside, so it opens without a refresh.
3. To refresh from the CSV files, put the `data/` folder somewhere and set the **DataFolder** parameter (Transform data, then Manage parameters; the default is `C:\Olist_Data\`) to that folder, ending with a backslash. Then choose Refresh.
4. To rerun the checks: `pip install pandas scipy`, then from the repo root run `python checks/guide_checks.py` and `python checks/powerbi_vs_pandas.py`.

## Data

[Olist Brazilian E-commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) by Olist, licensed CC BY-NC-SA 4.0. Amounts are in Brazilian reais (R$). The optional geolocation file is cleaned in the model; it is not drawn on a map, because map visuals are switched off in this Power BI Desktop's settings, so revenue by state is shown as a bar chart.

## License

See [LICENSE](LICENSE).
