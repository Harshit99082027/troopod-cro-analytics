"""D2C funnel leakage diagnostic. SIMULATED data, fixed seed 20261224.
Question: where does the landing-to-purchase funnel leak most value, and what
are targeted fixes worth at the same traffic?"""
import numpy as np, pandas as pd
rng = np.random.default_rng(20261224)
N = 120000
device = rng.choice(["mobile", "desktop"], N, p=[0.74, 0.26])
source = rng.choice(["meta", "google", "organic", "whatsapp"], N, p=[0.48, 0.27, 0.15, 0.10])
load_s = np.round(rng.lognormal(np.log(2.6), 0.55, N) + np.where(device == "mobile", 0.7, 0), 2)
# stage probabilities: landing view -> product view -> add to cart -> checkout -> payment -> purchase
def stage(p):
    return rng.random(N) < np.clip(p, 0.01, 0.99)
view = stage(0.86 - 0.05 * (load_s > 4))
product = view & stage(0.52 + np.where(source == "google", 0.08, 0) - np.where(source == "meta", 0.05, 0))
atc = product & stage(0.34 + np.where(device == "desktop", 0.05, 0))
checkout = atc & stage(0.62 - np.where(device == "mobile", 0.09, 0))
payment = checkout & stage(0.71)
purchase = payment & stage(0.88)
aov = np.where(purchase, rng.lognormal(np.log(1380), 0.42, N), 0)
df = pd.DataFrame(dict(session_id=range(1, N + 1), device=device, source=source, load_seconds=load_s,
                       landing_view=view.astype(int), product_view=product.astype(int), add_to_cart=atc.astype(int),
                       checkout_start=checkout.astype(int), payment_start=payment.astype(int),
                       purchase=purchase.astype(int), revenue_inr=np.round(aov, 2), data_label="SIMULATED"))
df.head(5000).to_csv("simulated_funnel_sessions_extract.csv", index=False)  # 5,000-row extract; script regenerates all 120,000
stages = ["landing_view", "product_view", "add_to_cart", "checkout_start", "payment_start", "purchase"]
counts = [int(df[s].sum()) for s in stages]
mean_aov = df.loc[df.purchase == 1, "revenue_inr"].mean()
rows = []
for i, s in enumerate(stages):
    prev = N if i == 0 else counts[i - 1]
    rows.append(dict(stage=s, sessions=counts[i], step_conversion_pct=round(counts[i] / prev * 100, 1),
                     dropped=prev - counts[i],
                     # value of fixing this step to +5pp, holding downstream rates
                     ))
funnel = pd.DataFrame(rows); funnel["data_label"] = "SIMULATED"; funnel.to_csv("funnel_steps.csv", index=False)
# downstream purchase rate from each stage, to price a +5pp step fix
fix_rows = []
for i, s in enumerate(stages[:-1]):
    prev = N if i == 0 else counts[i - 1]
    downstream = counts[-1] / counts[i] if counts[i] else 0
    extra = prev * 0.05 * downstream
    fix_rows.append(dict(stage=s, extra_orders_from_plus5pp_step=int(round(extra)),
                         extra_revenue_inr=int(round(extra * mean_aov))))
fixes = pd.DataFrame(fix_rows).sort_values("extra_revenue_inr", ascending=False)
fixes["data_label"] = "SIMULATED"; fixes.to_csv("fix_value_ranking.csv", index=False)
mob = df[df.device == "mobile"]; desk = df[df.device == "desktop"]
slow = df[df.load_seconds > 4]; fast = df[df.load_seconds <= 2]
meta = df[df.source == "meta"]; goog = df[df.source == "google"]
overall_cvr = df.purchase.mean() * 100
best = fixes.iloc[0]
summary = pd.DataFrame([dict(metric=k, value=v, data_label="SIMULATED") for k, v in {
    "sessions": N, "overall_cvr_pct": round(overall_cvr, 2), "purchases": counts[-1],
    "mean_aov_inr": int(round(mean_aov)),
    "landing_to_product_pct": funnel.step_conversion_pct.iloc[1],
    "product_to_atc_pct": funnel.step_conversion_pct.iloc[2],
    "atc_to_checkout_pct": funnel.step_conversion_pct.iloc[3],
    "checkout_to_payment_pct": funnel.step_conversion_pct.iloc[4],
    "mobile_cvr_pct": round(mob.purchase.mean() * 100, 2), "desktop_cvr_pct": round(desk.purchase.mean() * 100, 2),
    "slow_load_share_pct": round(len(slow) / N * 100, 1),
    "slow_cvr_pct": round(slow.purchase.mean() * 100, 2), "fast_cvr_pct": round(fast.purchase.mean() * 100, 2),
    "meta_cvr_pct": round(meta.purchase.mean() * 100, 2), "google_cvr_pct": round(goog.purchase.mean() * 100, 2),
    "best_fix_stage": best.stage, "best_fix_extra_orders": int(best.extra_orders_from_plus5pp_step),
    "best_fix_extra_revenue_inr": int(best.extra_revenue_inr),
    "second_fix_stage": fixes.iloc[1].stage, "second_fix_extra_revenue_inr": int(fixes.iloc[1].extra_revenue_inr),
}.items()])
summary.to_csv("summary.csv", index=False)
s = dict(zip(summary.metric, summary.value))
with open("findings.md", "w") as f:
    f.write(f"""# Findings (SIMULATED data, seed 20261224)

- {N:,} simulated D2C sessions converted at {s['overall_cvr_pct']}% ({s['purchases']:,} purchases, mean AOV INR {s['mean_aov_inr']:,}). Step conversion: landing to product {s['landing_to_product_pct']}%, product to add-to-cart {s['product_to_atc_pct']}%, cart to checkout {s['atc_to_checkout_pct']}%, checkout to payment {s['checkout_to_payment_pct']}%.
- Pricing each step at +5pp with downstream rates held: the best fix is {s['best_fix_stage']} (about {s['best_fix_extra_orders']:,} extra orders, INR {s['best_fix_extra_revenue_inr']:,} per {N:,} sessions), ahead of {s['second_fix_stage']} (INR {s['second_fix_extra_revenue_inr']:,}). Early-funnel fixes compound through every later step, so page and offer work outranks checkout polish.
- Mobile converted at {s['mobile_cvr_pct']}% vs desktop {s['desktop_cvr_pct']}%, and slow pages (over 4s, {s['slow_load_share_pct']}% of sessions) at {s['slow_cvr_pct']}% vs {s['fast_cvr_pct']}% for fast pages, so speed and mobile layout are the first engineering asks.
- Meta traffic converted at {s['meta_cvr_pct']}% vs Google {s['google_cvr_pct']}%, consistent with colder intent needing a stronger landing-page match rather than a generic product page.
- Action: fix landing-to-product match for paid social, compress mobile load time, then re-measure step rates weekly by device and source in one funnel dashboard.
- Limits: simulated stage rates; real diagnosis needs event-level timestamps, bot filtering, payment failure codes and returns-adjusted revenue.
""")
print(summary.to_string(index=False)); print(funnel); print(fixes)
