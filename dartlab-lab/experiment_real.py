#!/usr/bin/env python3
"""Real DartLab engine session for POIDH 1618, approved by Collins 19 Dec 2026.

Same research question, seed and inputs as experiment_shadow.py, but every
number below comes from the actual DartLab Genome six engine preview code
in repo/engines/six-engine-preview, imported read only. Standard library
only, no network, no credentials, no wallet, nothing submitted.
"""
import hashlib, json, random, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINES = HERE / "repo" / "engines" / "six-engine-preview"
sys.path.insert(0, str(ENGINES))
from connectivity import graph
from push_sum import push_sum
from queue_mm1 import queue
from regret_matching import regret
from causal import estimate
from ramsey import ramsey

SEED = 20261219
rng = random.Random(SEED)
timings = {}

def timed(name, fn):
    t0 = time.perf_counter()
    out = fn()
    timings[name] = round(time.perf_counter() - t0, 4)
    return out

# Same graph construction as shadow (rng consumption order preserved)
edges = set()
for base in (0, 12):
    for i in range(12):
        a, b = base + i, base + (i + 1) % 12
        edges.add((min(a, b), max(a, b)))
    for _ in range(10):
        a, b = base + rng.randrange(12), base + rng.randrange(12)
        if a != b:
            edges.add((min(a, b), max(a, b)))
edges.add((11, 12))
edges = sorted(edges)
edge_lists = [list(e) for e in edges]

conn = {
    "intact": timed("connectivity_intact", lambda: graph(dict(nodes=24, edges=edge_lists))),
    "ordinary_source_3_removed": graph(dict(nodes=24, edges=edge_lists, removed=[3])),
    "bridge_source_11_removed": graph(dict(nodes=24, edges=edge_lists, removed=[11])),
}

loads = [round(rng.uniform(2.0, 4.0), 3) for _ in range(12)] + \
        [round(rng.uniform(7.0, 10.0), 3) for _ in range(12)]
sym = []
for a, b in edges:
    sym += [[a, b], [b, a]]
sym_cut = [e for e in sym if set(e) != {11, 12}]
push = {
    "true_mean_value_per_hour": round(sum(loads) / len(loads), 4),
    "intact_300_steps": timed("push_sum_intact", lambda: push_sum(dict(initial=loads, edges=sym, steps=300))),
    "bridge_cut_300_steps": push_sum(dict(initial=loads, edges=sym_cut, steps=300)),
    "directed_path_50_steps": push_sum(dict(initial=[float(i) for i in range(8)], edges=[[i, i + 1] for i in range(7)], steps=50)),
}
cut_est = push["bridge_cut_300_steps"]["estimates"]
push["bridge_cut_node0_estimate"] = round(cut_est[0], 4)
push["bridge_cut_node0_error_pct"] = round(100 * (cut_est[0] - push["true_mean_value_per_hour"]) / push["true_mean_value_per_hour"], 1)
push["bridge_cut_spread"] = round(max(cut_est) - min(cut_est), 4)

queue_sweep = [dict(arrival_per_day=lam, **queue(dict(arrival_rate=lam, service_rate=6.0)))
               for lam in (2, 3, 4, 5, 5.5, 5.9, 6.5)]

payoffs = [[14.0, 9.0, 3.0], [8.0, 10.0, 7.0], [5.0, 6.0, 6.5]]
reg = timed("regret_10000_steps", lambda: regret(dict(payoffs=payoffs, steps=10000)))

rows = []
for _ in range(6000):
    quality = rng.choice([0, 1])
    deep = 1 if rng.random() < (0.8 if quality else 0.2) else 0
    outcome = 2.0 * deep + 5.0 * quality + rng.gauss(0, 1.0)
    rows.append({"t": deep, "y": outcome, "quality": quality})
protocol = dict(treatment="t", outcome="y", estimand="ATE", selection="unselected",
                confounders=["quality"], mediators=[], colliders=[],
                adjust=["quality"], observed=["t", "y", "quality"],
                edges=[["quality", "t"], ["quality", "y"], ["t", "y"]])
protocol.update(dict.fromkeys(
    ["consistency", "exchangeability", "measurement",
     "temporal_order", "no_interference", "positivity"], True))
causal = timed("causal_6000_rows", lambda: estimate(protocol, rows))
naive = (sum(r["y"] for r in rows if r["t"]) / sum(1 for r in rows if r["t"])
         - sum(r["y"] for r in rows if not r["t"]) / sum(1 for r in rows if not r["t"]))

ram = {
    "nodes_5": timed("ramsey_5", lambda: ramsey(dict(nodes=5))),
    "nodes_6": timed("ramsey_6", lambda: ramsey(dict(nodes=6))),
}

results = {
    "seed": SEED,
    "engine_source": "repo/engines/six-engine-preview (cloned 19 Dec 2026, HEAD 2234e9e7b1298a3acef31fd3f999ff5118d18650)",
    "connectivity": conn,
    "push_sum": push,
    "queue_sweep_mu_6_per_day": queue_sweep,
    "regret_matching": reg,
    "causal": {"true_effect_by_construction": 2.0,
               "naive_deep_minus_shallow": round(naive, 3),
               "engine_result": causal, "rows": len(rows)},
    "ramsey": ram,
    "timings_seconds": timings,
}
blob = json.dumps(results, sort_keys=True, allow_nan=False, default=str)
results["canonical_sha256_excluding_timings"] = hashlib.sha256(
    json.dumps({k: v for k, v in results.items() if k != "timings_seconds"},
               sort_keys=True, allow_nan=False, default=str).encode()).hexdigest()
print(json.dumps(results, indent=2, sort_keys=True, allow_nan=False, default=str))
