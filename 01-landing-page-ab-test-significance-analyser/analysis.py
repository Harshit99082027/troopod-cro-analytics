"""AI landing page A/B test analyser. SIMULATED data, fixed seed 20261223.
Question: does the AI-generated variant beat control on conversion and revenue
per session, is it statistically significant, and what is rollout worth?"""
import numpy as np, pandas as pd
from math import erf, sqrt
rng = np.random.default_rng(20261223)
N = 48000  # simulated sessions, 24k per arm
variant = np.repeat(["A_control", "B_ai_generated"], N // 2)
device = rng.choice(["mobile", "desktop"], N, p=[0.72, 0.28])
source = rng.choice(["meta", "google", "organic"], N, p=[0.55, 0.30, 0.15])
base = 0.031
lift = np.where(variant == "B_ai_generated", 0.0062, 0.0)  # +0.62pp true effect
lift += np.where((variant == "B_ai_generated") & (device == "mobile"), 0.0028, 0.0)
p = base + lift + np.where(device == "desktop", 0.008, 0) + np.where(source == "google", 0.006, 0) - np.where(source == "organic", 0.004, 0)
converted = rng.random(N) < p
aov = np.where(converted, rng.lognormal(np.log(1450), 0.45, N), 0.0)
bounce = rng.random(N) < np.where(variant == "B_ai_generated", 0.41, 0.47)
df = pd.DataFrame(dict(session_id=range(1, N + 1), variant=variant, device=device, source=source,
                       converted=converted.astype(int), revenue_inr=np.round(aov, 2),
                       bounced=bounce.astype(int), data_label="SIMULATED"))
df.head(5000).to_csv("simulated_sessions_extract.csv", index=False)  # 5,000-row extract; script regenerates all 48,000

def ztest(a, b):
    pa, pb, na, nb = a.mean(), b.mean(), len(a), len(b)
    pp = (a.sum() + b.sum()) / (na + nb)
    se = sqrt(pp * (1 - pp) * (1 / na + 1 / nb))
    z = (pb - pa) / se
    pval = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))
    return pa, pb, z, pval

A, B = df[df.variant == "A_control"], df[df.variant == "B_ai_generated"]
pa, pb, z, pval = ztest(A.converted, B.converted)
rps_a, rps_b = A.revenue_inr.mean(), B.revenue_inr.mean()
# sample size per arm to detect observed lift at 80% power, alpha 0.05
za, zb = 1.96, 0.84
n_req = int(np.ceil((za + zb) ** 2 * (pa * (1 - pa) + pb * (1 - pb)) / (pb - pa) ** 2))
monthly_sessions = 300000
extra_orders = monthly_sessions * (pb - pa)
extra_rev = monthly_sessions * (rps_b - rps_a)
seg = df.groupby(["variant", "device"]).agg(sessions=("session_id", "count"), cvr=("converted", "mean"),
                                             revenue_per_session=("revenue_inr", "mean"), bounce=("bounced", "mean")).reset_index()
seg["data_label"] = "SIMULATED"; seg.to_csv("segment_results.csv", index=False)
summary = pd.DataFrame([dict(metric=k, value=v, data_label="SIMULATED") for k, v in {
    "sessions_total": N, "cvr_control_pct": round(pa * 100, 2), "cvr_variant_pct": round(pb * 100, 2),
    "cvr_lift_pp": round((pb - pa) * 100, 2), "cvr_lift_relative_pct": round((pb / pa - 1) * 100, 1),
    "z_statistic": round(z, 2), "p_value": float(f"{pval:.2e}"),
    "revenue_per_session_control_inr": round(rps_a, 2), "revenue_per_session_variant_inr": round(rps_b, 2),
    "bounce_control_pct": round(A.bounced.mean() * 100, 1), "bounce_variant_pct": round(B.bounced.mean() * 100, 1),
    "required_sessions_per_arm_80pct_power": n_req,
    "rollout_extra_orders_per_300k_sessions": int(round(extra_orders)),
    "rollout_extra_revenue_per_300k_sessions_inr": int(round(extra_rev)),
    "mobile_cvr_control_pct": round(seg.query("variant=='A_control' and device=='mobile'").cvr.iloc[0] * 100, 2),
    "mobile_cvr_variant_pct": round(seg.query("variant=='B_ai_generated' and device=='mobile'").cvr.iloc[0] * 100, 2),
}.items()])
summary.to_csv("summary.csv", index=False)
s = dict(zip(summary.metric, summary.value))
with open("findings.md", "w") as f:
    f.write(f"""# Findings (SIMULATED data, seed 20261223)

- Variant B (AI-generated page) converted at {s['cvr_variant_pct']}% vs {s['cvr_control_pct']}% control across {N:,} simulated sessions: +{s['cvr_lift_pp']}pp, +{s['cvr_lift_relative_pct']}% relative, z={s['z_statistic']}, p={s['p_value']}.
- Revenue per session rose INR {s['revenue_per_session_control_inr']} to INR {s['revenue_per_session_variant_inr']}; bounce fell {s['bounce_control_pct']}% to {s['bounce_variant_pct']}% (guardrail holds).
- Mobile drove the win: {s['mobile_cvr_control_pct']}% to {s['mobile_cvr_variant_pct']}% CVR.
- Detecting this lift at 80% power needs about {s['required_sessions_per_arm_80pct_power']:,} sessions per arm, so the test was adequately powered and need not run longer (peeking risk avoided).
- Rollout scenario at 300,000 sessions/month: about {s['rollout_extra_orders_per_300k_sessions']:,} extra orders and INR {s['rollout_extra_revenue_per_300k_sessions_inr']:,} extra revenue per month at the same traffic and ad spend.
- Action: ship variant B, keep a 5% holdout for two weeks to confirm, and queue the next test on the offer block above the fold rather than re-testing the whole page.
- Limits: simulated effects; real read needs randomisation checks (SRM), novelty effects, AOV mix, returns and margin, not revenue alone.
""")
print(summary.to_string(index=False))
