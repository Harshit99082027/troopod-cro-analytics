# Campaign-to-Page Message Match and ROAS Waste Tracker
## Simulated data statement
All data is SIMULATED with a fixed seed in `analysis.py`. It is not Troopod data and not any real D2C brand data. Every CSV carries `data_label` = SIMULATED. Run `python3 analysis.py` to reproduce every number (pandas, numpy).

## Question
How much D2C ad spend lands on pages that do not match the ad promise, and what is fixing the match worth in ROAS?
## Method
900 simulated campaigns across five verticals, each scored 0 to 1 for ad-to-page message match (headline, offer and product consistency). Spend-weighted ROAS and CVR by match band, a log-ROAS regression with vertical controls, and a same-spend scenario lifting low-match pages only to mid-band ROAS via AI-generated matched variants.
## Finding
Blended ROAS was 1.38x on INR 46,952,918 simulated spend. 182 low-match campaigns (score under 0.4) absorbed 17.9% of spend and returned 0.82x ROAS at 2.11% CVR, vs 1.94x and 4.80% for strong-match campaigns. Message match kept a 1.518 coefficient in log-ROAS regression (R-squared 0.242) after vertical controls.
## Action and impact (simulated scenario)
Score every live campaign weekly, auto-generate a matched page variant for low scorers before pausing spend, and report ROAS by match band to clients. Lifting low-match pages to mid-band ROAS adds INR 3,419,170 revenue at the same spend and takes blended ROAS to 1.45x, up 5.3%.
## Limitations and real fields
Simulated match scores and effects. Real scoring needs ad copy and landing headline/offer extraction, attribution windows, frequency and incrementality checks before claiming causal ROAS lift.
## Interview explanation
"Brands blame targeting when the page breaks the ad's promise. I score match per campaign, show the spend sitting in low-match pages, and price the fix conservatively at mid-band ROAS, which makes it a weekly operations queue, not a one-off audit."
## Files
`analysis.py`, `summary.csv`, `match_band_performance.csv`, `match_regression.csv`, `simulated_campaigns.csv`, `findings.md`.
Keywords: message match, ROAS, campaign analytics, D2C, landing pages, AI page variants, regression, budget waste, Python.
