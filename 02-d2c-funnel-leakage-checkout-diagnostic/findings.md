# Findings (SIMULATED data, seed 20261224)

- 120,000 simulated D2C sessions converted at 5.39% (6,466 purchases, mean AOV INR 1,514). Step conversion: landing to product 51.5%, product to add-to-cart 35.3%, cart to checkout 55.6%, checkout to payment 72.0%.
- Pricing each step at +5pp with downstream rates held: the best fix is add_to_cart (about 917 extra orders, INR 1,388,047 per 120,000 sessions), ahead of product_view (INR 950,276). Early-funnel fixes compound through every later step, so page and offer work outranks checkout polish.
- Mobile converted at 4.98% vs desktop 6.56%, and slow pages (over 4s, 30.1% of sessions) at 4.89% vs 5.78% for fast pages, so speed and mobile layout are the first engineering asks.
- Meta traffic converted at 4.91% vs Google 6.19%, consistent with colder intent needing a stronger landing-page match rather than a generic product page.
- Action: fix landing-to-product match for paid social, compress mobile load time, then re-measure step rates weekly by device and source in one funnel dashboard.
- Limits: simulated stage rates; real diagnosis needs event-level timestamps, bot filtering, payment failure codes and returns-adjusted revenue.
