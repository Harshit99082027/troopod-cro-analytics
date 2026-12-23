"""Campaign-to-page message match tracker. SIMULATED data, fixed seed 20261225.
Question: how much ad spend lands on pages that do not match the ad promise,
and what is fixing match (or reallocating) worth in ROAS?"""
import numpy as np, pandas as pd
rng = np.random.default_rng(20261225)
N = 900  # simulated campaigns for D2C brands
vertical = rng.choice(["beauty", "fashion", "food", "home", "fitness"], N)
match = np.round(np.clip(rng.beta(3.2, 2.4, N), 0.05, 0.99), 2)  # ad-to-page message match score
spend = np.round(rng.lognormal(np.log(42000), 0.7, N), 0)
cpc = np.round(rng.lognormal(np.log(38), 0.35, N), 2)
clicks = (spend / cpc).astype(int)
cvr = np.clip(0.008 + 0.045 * match + rng.normal(0, 0.004, N), 0.002, 0.09)
orders = rng.binomial(np.maximum(clicks, 1), cvr)
aov = rng.lognormal(np.log(1350), 0.3, N)
revenue = np.round(orders * aov, 0)
df = pd.DataFrame(dict(campaign_id=range(1, N + 1), vertical=vertical, message_match_score=match,
                       spend_inr=spend, cpc_inr=cpc, clicks=clicks, cvr_pct=np.round(cvr * 100, 2),
                       orders=orders, revenue_inr=revenue,
                       roas=np.round(revenue / spend, 2), data_label="SIMULATED"))
df.to_csv("simulated_campaigns.csv", index=False)
df["match_band"] = pd.cut(df.message_match_score, [0, 0.4, 0.6, 0.8, 1.0],
                          labels=["low_under_0.4", "mid_0.4_0.6", "good_0.6_0.8", "strong_over_0.8"])
bands = df.groupby("match_band", observed=True).agg(
    campaigns=("campaign_id", "count"), spend_inr=("spend_inr", "sum"), revenue_inr=("revenue_inr", "sum"),
    clicks=("clicks", "sum"), orders=("orders", "sum")).reset_index()
bands["roas"] = (bands.revenue_inr / bands.spend_inr).round(2)
bands["cvr_pct"] = (bands.orders / bands.clicks * 100).round(2)
bands["spend_share_pct"] = (bands.spend_inr / bands.spend_inr.sum() * 100).round(1)
bands["data_label"] = "SIMULATED"; bands.to_csv("match_band_performance.csv", index=False)
low = df[df.message_match_score < 0.4]; strong = df[df.message_match_score >= 0.8]
blended_roas = df.revenue_inr.sum() / df.spend_inr.sum()
# scenario: lift low-match pages to mid-band ROAS via AI page variants (same spend)
mid_roas = bands.loc[bands.match_band == "mid_0.4_0.6", "roas"].iloc[0]
low_roas = low.revenue_inr.sum() / low.spend_inr.sum()
extra_rev_fix = low.spend_inr.sum() * (mid_roas - low_roas)
new_roas = (df.revenue_inr.sum() + extra_rev_fix) / df.spend_inr.sum()
# regression: log ROAS on match score + vertical dummies
X = pd.get_dummies(df[["vertical"]], drop_first=True).astype(float)
X.insert(0, "match_score", df.message_match_score); X.insert(0, "const", 1.0)
y = np.log(df.roas.clip(lower=0.05))
beta, *_ = np.linalg.lstsq(X.values, y.values, rcond=None)
pred = X.values @ beta; r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
reg = pd.DataFrame(dict(term=X.columns, coefficient=np.round(beta, 3), data_label="SIMULATED"))
reg.to_csv("match_regression.csv", index=False)
summary = pd.DataFrame([dict(metric=k, value=v, data_label="SIMULATED") for k, v in {
    "campaigns": N, "total_spend_inr": int(df.spend_inr.sum()), "blended_roas": round(blended_roas, 2),
    "low_match_campaigns": len(low), "low_match_spend_share_pct": round(low.spend_inr.sum() / df.spend_inr.sum() * 100, 1),
    "low_match_roas": round(low_roas, 2), "strong_match_roas": round(strong.revenue_inr.sum() / strong.spend_inr.sum(), 2),
    "low_match_cvr_pct": round(low.orders.sum() / low.clicks.sum() * 100, 2),
    "strong_match_cvr_pct": round(strong.orders.sum() / strong.clicks.sum() * 100, 2),
    "match_coefficient_log_roas": round(beta[1], 3), "regression_r2": round(r2, 3),
    "fix_low_to_mid_extra_revenue_inr": int(round(extra_rev_fix)),
    "roas_after_fix": round(new_roas, 2),
    "roas_uplift_after_fix_pct": round((new_roas / blended_roas - 1) * 100, 1),
}.items()])
summary.to_csv("summary.csv", index=False)
s = dict(zip(summary.metric, summary.value))
with open("findings.md", "w") as f:
    f.write(f"""# Findings (SIMULATED data, seed 20261225)

- Across {N} simulated D2C campaigns (INR {s['total_spend_inr']:,} spend, blended ROAS {s['blended_roas']}x), {s['low_match_campaigns']} campaigns scored under 0.4 on ad-to-page message match yet absorbed {s['low_match_spend_share_pct']}% of spend.
- Low-match campaigns returned {s['low_match_roas']}x ROAS at {s['low_match_cvr_pct']}% CVR vs {s['strong_match_roas']}x and {s['strong_match_cvr_pct']}% for strong-match (over 0.8) campaigns: the click was bought, then the page broke the ad's promise.
- In a log-ROAS regression with vertical controls, message match carries a coefficient of {s['match_coefficient_log_roas']} (R-squared {s['regression_r2']}), so the gap is not just vertical mix.
- Scenario: lifting low-match pages only to mid-band ROAS with AI-generated matched variants adds INR {s['fix_low_to_mid_extra_revenue_inr']:,} revenue at the same spend and takes blended ROAS to {s['roas_after_fix']}x, up {s['roas_uplift_after_fix_pct']}%.
- Action: score every live campaign for message match weekly, auto-generate a matched page variant for low scorers before pausing spend, and report ROAS by match band in the client dashboard.
- Limits: simulated match scores and effects; real scoring needs ad copy, landing headline/offer extraction, attribution windows and incrementality checks.
""")
print(summary.to_string(index=False)); print(bands)
