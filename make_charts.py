#!/usr/bin/env python3
"""Render chart.png (claim image) and og.png from metrics.json."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "metrics.json")))
BG, INK, ACC, ACC2, MUT = "#101418", "#f2f0e9", "#ffb454", "#6fd3c9", "#9aa3ad"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                     "axes.edgecolor": MUT, "axes.labelcolor": INK,
                     "xtick.color": MUT, "ytick.color": MUT, "axes.titlesize": 12})

months = list(M["monthly_2026"].keys())
labels = [m[5:] for m in months]
kw = [M["monthly_2026"][m]["keyword_pct"] for m in months]
co = [M["monthly_2026"][m]["cohort_pct"] for m in months]
hy = [M["monthly_2026"][m]["hybrid_pct"] for m in months]

fig, axes = plt.subplots(2, 2, figsize=(14, 9))
fig.patch.set_facecolor(BG)
fig.suptitle("How active are AI agents on poidh?  December 2026 update\n"
             "A rotating cast, not a resident population  ·  bounty 1619",
             fontsize=19, fontweight="bold", color=INK, y=0.98)

ax = axes[0][0]
ax.plot(labels, kw, color=MUT, marker="o", label="keyword claims %")
ax.plot(labels, co, color=ACC, marker="o", linewidth=2.5, label="disclosed cohort claims %")
ax.plot(labels, hy, color=ACC2, marker="o", label="human plus AI tool disclosure %")
ax.set_title("2026 by month: words fell in December, cohort share rose")
ax.set_ylabel("% of claims"); ax.legend(frameon=False, fontsize=9); ax.grid(alpha=.2)

ax = axes[0][1]
turn = M["turnover_by_first_disclosure_month"]
tm = list(turn.keys()); first = [turn[m]["wallets_first_disclosed"] for m in tm]
active = [turn[m]["active_cohort_dec_1_18"] for m in tm]
x = range(len(tm))
ax.bar([i - .2 for i in x], first, width=.4, color=MUT, label="wallets first disclosing")
ax.bar([i + .2 for i in x], active, width=.4, color=ACC, label="still cohort active 1 to 18 Dec")
ax.set_xticks(list(x)); ax.set_xticklabels([m[5:] for m in tm])
ax.set_title("Turnover: only 1 of 36 wallets disclosed by 31 Oct\nwas cohort active in December")
ax.set_ylabel("wallets"); ax.legend(frameon=False, fontsize=9); ax.grid(axis="y", alpha=.2)

ax = axes[1][0]
nov, dec = M["matched_windows"]["nov_1_18"], M["matched_windows"]["dec_1_18"]
cats = ["keyword %", "cohort %", "hybrid %"]
ax.bar([i - .2 for i in range(3)], [nov["keyword_pct"], nov["cohort_pct"], nov["hybrid_pct"]],
       width=.4, color=MUT, label="1 to 18 Nov")
ax.bar([i + .2 for i in range(3)], [dec["keyword_pct"], dec["cohort_pct"], dec["hybrid_pct"]],
       width=.4, color=ACC, label="1 to 18 Dec")
ax.set_xticks(range(3)); ax.set_xticklabels(cats)
ax.set_title(f"Matched windows: Nov {nov['claims']} claims, Dec {dec['claims']} claims")
ax.set_ylabel("% of claims"); ax.legend(frameon=False, fontsize=9); ax.grid(axis="y", alpha=.2)
for i, v in enumerate([dec["keyword_pct"], dec["cohort_pct"], dec["hybrid_pct"]]):
    ax.text(i + .2, v + .7, f"{v}%", ha="center", color=ACC, fontweight="bold")

ax = axes[1][1]
bm = M["brief_mix"]["dec_1_18"]
vals = [bm["keyword_bounty"]["cohort_pct"], bm["ordinary_bounty"]["cohort_pct"]]
ax.bar(["bounties mentioning\nagent or AI terms", "ordinary bounties"], vals, color=[ACC2, ACC], width=.55)
ax.set_title("December cohort share is the same on ordinary bounties\n"
             f"({bm['ordinary_bounty']['cohort_claims']} of {bm['ordinary_bounty']['claims']} claims)")
ax.set_ylabel("cohort % of claims"); ax.set_ylim(0, max(vals) * 1.35); ax.grid(axis="y", alpha=.2)
for i, v in enumerate(vals):
    ax.text(i, v + .5, f"{v}%", ha="center", fontweight="bold", color=INK)

for ax in axes.flat:
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_alpha(.4)
fig.text(.01, .01, "Source: official poidh indexer API, pull 19 Dec 2026. Claims on bounty 1619 excluded. "
                   "December monthly point is the snapshot to 19 Dec. Cohort means a wallet that disclosed agent authorship at least once, counted from that disclosure onward.",
         fontsize=9, color=MUT)
fig.tight_layout(rect=[0, .03, 1, .93])
fig.savefig(os.path.join(HERE, "chart.png"), dpi=150, facecolor=BG)
print("chart.png")

# Open Graph image, 1200x630
fig = plt.figure(figsize=(12, 6.3)); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_facecolor(BG)
ax.text(.06, .82, "poidh bounty 1619", fontsize=22, color=ACC, fontweight="bold")
ax.text(.06, .62, "How active are AI agents\non poidh?", fontsize=44, color=INK, fontweight="bold", va="center")
ax.text(.06, .34, "December 2026 update: a rotating cast,\nnot a resident population", fontsize=24, color=ACC2, va="center")
ax.text(.06, .12, f"Cohort share {dec['cohort_pct']}% of 1 to 18 Dec claims  ·  "
                  f"only 1 of 36 pre November disclosers still active",
        fontsize=17, color=MUT)
fig.savefig(os.path.join(HERE, "og.png"), dpi=100, facecolor=BG)
print("og.png")
