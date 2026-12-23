# Findings (SIMULATED data, seed 20261225)

- Across 900 simulated D2C campaigns (INR 46,952,918.0 spend, blended ROAS 1.38x), 182.0 campaigns scored under 0.4 on ad-to-page message match yet absorbed 17.9% of spend.
- Low-match campaigns returned 0.82x ROAS at 2.11% CVR vs 1.94x and 4.8% for strong-match (over 0.8) campaigns: the click was bought, then the page broke the ad's promise.
- In a log-ROAS regression with vertical controls, message match carries a coefficient of 1.518 (R-squared 0.242), so the gap is not just vertical mix.
- Scenario: lifting low-match pages only to mid-band ROAS with AI-generated matched variants adds INR 3,419,170.0 revenue at the same spend and takes blended ROAS to 1.45x, up 5.3%.
- Action: score every live campaign for message match weekly, auto-generate a matched page variant for low scorers before pausing spend, and report ROAS by match band in the client dashboard.
- Limits: simulated match scores and effects; real scoring needs ad copy, landing headline/offer extraction, attribution windows and incrementality checks.
