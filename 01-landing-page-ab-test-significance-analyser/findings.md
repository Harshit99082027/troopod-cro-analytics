# Findings (SIMULATED data, seed 20261223)

- Variant B (AI-generated page) converted at 4.36% vs 3.37% control across 48,000 simulated sessions: +0.99pp, +29.5% relative, z=5.64, p=1.73e-08.
- Revenue per session rose INR 55.0 to INR 69.45; bounce fell 46.8% to 41.1% (guardrail holds).
- Mobile drove the win: 3.26% to 4.14% CVR.
- Detecting this lift at 80% power needs about 5,917.0 sessions per arm, so the test was adequately powered and need not run longer (peeking risk avoided).
- Rollout scenario at 300,000 sessions/month: about 2,975.0 extra orders and INR 4,335,930.0 extra revenue per month at the same traffic and ad spend.
- Action: ship variant B, keep a 5% holdout for two weeks to confirm, and queue the next test on the offer block above the fold rather than re-testing the whole page.
- Limits: simulated effects; real read needs randomisation checks (SRM), novelty effects, AOV mix, returns and margin, not revenue alone.
