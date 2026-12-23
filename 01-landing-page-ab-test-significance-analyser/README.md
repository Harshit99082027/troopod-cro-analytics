# AI Landing Page A/B Test and Statistical Significance Analyser
## Simulated data statement
All data is SIMULATED with a fixed seed in `analysis.py`. It is not Troopod data and not any real D2C brand data. Every CSV carries `data_label` = SIMULATED. Run `python3 analysis.py` to reproduce every number (pandas, numpy).

## Question
Does an AI-generated landing page variant beat control on conversion rate and revenue per session, is the lift statistically significant, and what is rollout worth at the same traffic?
## Method
48,000 simulated sessions split evenly between control and AI variant, by device and traffic source. Two-proportion z-test for CVR, revenue per session and bounce as guardrail, mobile/desktop segment read, and a sample-size calculation for 80% power at alpha 0.05 so the test is not stopped early or run forever.
## Finding
Variant converted at 4.36% vs 3.37% control (+0.99pp, +29.5% relative, z = 5.64, p < 0.001). Revenue per session rose INR 55.00 to INR 69.45 and bounce fell 46.8% to 41.1%. Mobile drove the win (3.26% to 4.14%). Only about 5,917 sessions per arm were needed to detect this lift, so the test was well powered.
## Action and impact (simulated scenario)
Ship the variant with a 5% holdout for two weeks, then test the offer block next instead of re-testing the whole page. At 300,000 sessions a month, rollout is worth about 2,975 extra orders and INR 4,335,930 extra revenue monthly at the same ad spend.
## Limitations and real fields
Simulated effect sizes. Real read needs randomisation ratio checks, novelty effects, AOV mix, returns and contribution margin, plus session quality filters. Real fields: session_id, variant assignment, device, source, conversion event, order value, returns.
## Interview explanation
"I would never call a page winner on raw CVR alone. I check significance, revenue per session, a bounce guardrail and the mobile segment, then price rollout at current traffic so the founder sees rupees, not just percentages."
## Files
`analysis.py`, `summary.csv`, `segment_results.csv`, `simulated_sessions_extract.csv` (5,000-row extract; script regenerates all 48,000), `findings.md`.
Keywords: A/B testing, conversion rate optimisation, statistical significance, z-test, sample size, revenue per session, landing pages, Python.
