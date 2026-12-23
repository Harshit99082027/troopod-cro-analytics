# D2C Funnel Leakage and Checkout Drop-off Diagnostic
## Simulated data statement
All data is SIMULATED with a fixed seed in `analysis.py`. It is not Troopod data and not any real D2C brand data. Every CSV carries `data_label` = SIMULATED. Run `python3 analysis.py` to reproduce every number (pandas, numpy).

## Question
Where does the landing-to-purchase funnel leak the most value for a D2C brand, and which fix should come first?
## Method
120,000 simulated sessions through six stages (landing view, product view, add to cart, checkout, payment, purchase) by device, source and page load time. Each step is priced at +5pp step conversion with downstream rates held, so fixes are ranked in extra orders and rupees, not just drop-off counts.
## Finding
Overall CVR was 5.39% (6,466 purchases, mean AOV INR 1,514). Step conversion: landing to product 51.5%, product to add-to-cart 35.3%, cart to checkout 55.6%, checkout to payment 72.0%. The best-priced fix is product-to-cart (about 917 extra orders, INR 1,388,047 per 120,000 sessions), ahead of landing-to-product (INR 950,276). Mobile converted at 4.98% vs desktop 6.56%; slow pages over 4 seconds (30.1% of sessions) at 4.89% vs 5.78% fast. Meta traffic converted at 4.91% vs Google 6.19%.
## Action and impact (simulated scenario)
Fix offer and product-page match for paid social first, compress mobile load time, then track step rates weekly by device and source in one funnel dashboard. Early-funnel fixes compound through every later step, so page work outranks checkout polish.
## Limitations and real fields
Simulated stage rates. Real diagnosis needs event timestamps, bot filtering, payment failure codes, COD vs prepaid split and returns-adjusted revenue.
## Interview explanation
"Drop-off counts mislead because early steps have more sessions. I price every step in rupees at the same traffic, which is why product-to-cart beats checkout fixes here, and I split by device, source and load speed to find who owns each leak."
## Files
`analysis.py`, `summary.csv`, `funnel_steps.csv`, `fix_value_ranking.csv`, `simulated_funnel_sessions_extract.csv` (5,000-row extract; script regenerates all 120,000), `findings.md`.
Keywords: funnel analytics, D2C, checkout drop-off, conversion rate, page speed, device and source segmentation, scenario pricing, Python.
