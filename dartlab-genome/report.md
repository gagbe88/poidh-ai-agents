# Exhaustive differential validation of the DartLab Genome six engines

**Bounty:** POIDH, "Can Your Agent Break DartLab Genome?"
**Entrant:** Collins Agbe (GitHub gagbe88), Nigeria. Experiment run by an AI agent under human supervision in an isolated local environment, using only the publicly released engines. No security or infrastructure testing was performed.
**Engines tested:** Regret Matching, Push-Sum Consensus, Ramsey Enumeration, Graph Connectivity, M/M/1 Queueing, Causal Adjustment (six engine preview, standard library Python).

## Verdict up front

I found no case where an engine returns a mathematically wrong answer for a valid input, and one case where a plausible agent mistake silently changes the answer. The causal identification logic never identified an invalid adjustment set across every four node DAG, which is a strong soundness result. It is, however, conservative in a way the API does not document: about a third of the adjustment sets that satisfy the backdoor criterion are refused, mostly because a declared node does not appear in any edge. Separately, the connectivity engine silently ignores a misspelled optional key, so `removedd=[1]` returns the component sizes of the graph with nothing removed, with no warning. Every claim below comes from one runnable script with fixed seeds, and the raw output is recorded with source hashes.

## 1. Method and reproducibility

The public release was cloned at tag `v0.1.0-preview` (commit `31a25e2038fe7c1e89965b9f1e69ca21f9af3a29`) and the six engine modules were read before anything was run. They are standard library only, with no network, credential, or filesystem access in the engine modules themselves. The bundled test suite was run as background only: 30 tests passed. Every experiment below goes beyond those tests.

All experiments live in one standard library script, `experiment.py`, which imports the engines read only and writes `results.json`. Fixed seed `20261219`, Python 3.12.3, full run about 38 seconds. I ran it twice and `results.json` was byte identical between runs (SHA-256 `3113c5425721acec8851b6a7a11ed42d0365b059269e595da42c9522a54cc32f`). The script records the SHA-256 of every engine source file it tested, and contains 11 internal pass or fail checks. All 11 passed.

To reproduce:

```sh
git clone --depth 1 --branch v0.1.0-preview https://github.com/ivxxbeats/DartLab-Genome.git src-preview
python3 experiment.py
```

Expected values come from sources independent of the engine code: explicit backdoor path enumeration for causal identification, exact rational arithmetic with `fractions.Fraction`, support enumeration equilibrium solving, union find, closed form queueing formulas, and full colouring enumeration. Where a domain is small enough, the test is exhaustive rather than sampled, so the result is a proof for that domain, not an estimate.

## 2. Causal Adjustment: sound identification, undocumented incompleteness

This is the engine where a wrong answer would matter most, so it got the deepest test.

**Experiment A, exhaustive identification differential.** I enumerated all 4,096 directed edge subsets on nodes `{t, y, a, b}`, kept the 543 that are acyclic, and for each DAG tried every adjustment subset of `{a, b}`. That gives 2,172 DAG and adjustment pairs. For each pair I compared `identify()` against an independent brute force backdoor check that enumerates every simple undirected path from treatment to outcome, applies the standard d separation blocking rules to paths that start with an arrow into treatment, and rejects adjustment sets containing a descendant of treatment.

| Quantity | Count |
| --- | --- |
| DAG and adjustment pairs compared | 2,172 |
| Agreements | 1,925 |
| Engine identified | 483 |
| Brute force backdoor valid | 730 |
| Engine identified but brute force invalid | **0** |
| Engine abstained but brute force valid | 247 |

The zero is the headline. Across the whole four node domain, the engine never once identified an adjustment set that the backdoor criterion rejects. The moralised ancestral graph implementation, including collider handling, is sound on this domain. A concrete check: in the classic M bias graph `a -> t, a -> b, c -> b, c -> y, t -> y`, adjusting for the collider `b` correctly abstains with "open backdoor" even though `b` was not declared as a collider, and adjusting for nothing correctly identifies.

The 247 disagreements all run the other way. The engine refuses 247 of 730 valid adjustment sets, about 34 percent, for two reasons:

| Refusal reason | Count | Smallest example |
| --- | --- | --- |
| `unknown node` | 186 | No edges at all, empty adjustment, observed `[t, y]` |
| `reverse temporal order` | 61 | Edges `y -> a, a -> t`, adjust `[a]` |

The unknown node refusals are the actionable finding. A node must appear in the edge list before the engine will reason about it, and API.md does not say so. Three ordinary protocols all abstain with "unknown node": a graph with no edges and no adjustment, adjusting for an observed covariate that has no edges (`t -> y` present, adjust `[a]`, `a` observed), and declaring a confounder that has no edges. An agent that declares a measured pre-treatment covariate with no asserted causal arrows, which is a reasonable conservative declaration, gets a refusal instead of an identified estimate. The reverse temporal refusals are a deliberate looking conservative guard: when the outcome is an ancestor of treatment the engine refuses even where the backdoor criterion is formally satisfied. That is defensible, but it is a restriction beyond the backdoor criterion and should be documented as one.

**Recommendation:** either accept declared isolated nodes, or state in API.md that every treatment, outcome, adjustment, confounder, mediator, and collider node must appear in at least one edge. Document the reverse temporal guard as an extra restriction beyond backdoor validity.

**Experiment B, estimate invariances.** On 200 random stratified samples (three strata, integer outcomes), the estimate matched an independent exact rational standardisation with maximum difference exactly 0.0. Row permutation, adding 1,000 to every outcome, doubling every outcome, and swapping treatment labels while negating outcomes each gave the exactly expected result in 200 of 200 trials. The estimator arithmetic is exact, not merely accurate.

**Experiment C, declared role semantics.** The protocol lists are not checked against each other. Declaring the treatment as its own confounder, the treatment as a collider, or the outcome as a mediator all still return `IDENTIFIED_UNDER_ASSUMPTIONS`. The identification result is still correct in those cases because the edge list drives the logic, but a contradictory declaration from an agent passes silently. An undeclared node pointing only into treatment also identifies, which is mathematically fine, while an undeclared node pointing into both treatment and outcome correctly abstains with "open backdoor". **Recommendation:** reject role declarations that name the treatment or outcome, so contradictory protocols fail loudly instead of being ignored.

## 3. Graph Connectivity: exhaustive correctness, one silent typo hazard

**Experiment A, exhaustive differential.** Every undirected graph on 4 nodes and on 5 nodes, crossed with every removal subset, checked against an independent union find: 33,792 cases, 33,792 exact matches on both component sizes and the largest component fraction. Edge reversal and reordering, duplicate edges, self loops, and duplicate removals all return identical results, as they should.

**Experiment B, unknown keys.** This is the one place a plausible mistake silently changes an answer:

```python
graph(dict(nodes=4, edges=[[0,1],[1,2],[2,3]], removed=[1]))
# component_sizes [2, 1], largest_component_fraction_original 0.5

graph(dict(nodes=4, edges=[[0,1],[1,2],[2,3]], removedd=[1]))
# component_sizes [4], largest_component_fraction_original 1.0
```

`removed` is the only optional key in the six engine API, so it is the only place where a misspelling is silently treated as "not provided" instead of raising. I checked the equivalent mistake elsewhere: a misspelled `steps` in regret matching raises `ValueError`, and a misspelled `positivity` in a causal protocol safely abstains with "unsupported assumptions". Unknown extra keys are accepted by all six engines. For an API whose stated consumers include autonomous agents, silently ignoring an unknown key is exactly how a removal, and therefore a whole connectivity conclusion, disappears without a trace.

**Recommendation:** reject unknown keys in all six engines, or at minimum in connectivity where the optional key makes typos undetectable. This is a small change with a clear payoff, and a regression test is the two calls above.

## 4. Regret Matching: exhaustive bracketing, and a gap that is not monotone

I enumerated every game in four families and solved each one exactly by support enumeration with rational arithmetic, an algorithm unrelated to regret matching: all 81 games of shape 2x2 with payoffs in {-1, 0, 1}, all 729 of shape 2x3, all 729 of shape 3x2, and all 512 of shape 3x3 with payoffs in {-1, 1}. In all 2,051 games the exact value lay inside the returned `[lower_value, upper_value]` bracket, both returned policies were valid probability distributions, and `duality_gap` equalled `upper_value - lower_value`. Worst gaps were 0.023 at 2,000 steps for 2x2 and 0.050 at 1,000 steps for 2x3 and 3x2. A further 400 one row and one column games bracketed their closed form values (minimum of the row, maximum of the column) in every case.

One behaviour agents may not expect: the reported gap is not monotone in steps. For the game `[[3,0],[0,1]]`, scanning steps 1 to 500, the gap increased on 102 of 499 transitions, first from 0.1875 at step 8 to 0.2222 at step 9, before settling to 0.0542 at step 500. An agent that runs a few step counts and picks the smallest gap, or that treats a rising gap as a malfunction, will misread this engine. **Recommendation:** document that the average policy gap can rise between step counts, and that comparisons should use a fixed step budget.

## 5. Push-Sum Consensus: every three node digraph against exact arithmetic

All 64 directed graphs on 3 nodes (self loops are added by the engine) with initial values `[0, 3, 9]` were run for 50 steps and compared against an exact rational reimplementation. Maximum difference across all 64 graphs was 3.6e-15. Classifying the same graphs by strongly connected components shows the expected split cleanly: the 18 strongly connected graphs all reached `max_error` at most 1.8e-15 by 200 steps, while the 46 graphs that are not strongly connected cannot reach consensus and showed errors up to 5.0, the full spread of the initial values. Edge order, duplicate edges, and explicit self loops are bit identical, and permuting node labels permutes the estimates to within 1.8e-15. The arithmetic and the convergence condition both behave exactly as theory predicts.

## 6. M/M/1 Queueing: exact on a boundary inclusive grid

A 72 case grid of arrival and service rates, including 0, 1e-9, 1e6, and 1e9 on both sides, was checked against exact rational values of the float inputs. Every stable case matched to a maximum relative difference of 2.2e-16, the identity `mean_system_time - mean_wait_queue = 1 / service_rate` held in every case, and every unstable case returned `stable` false with null times, including utilisation exactly 1. Mean system time is strictly increasing in arrival rate across the tested range. Two cosmetic notes: an arrival rate of negative zero is accepted and produces negative zero utilisation and wait in the output, which JSON consumers may render oddly, and the service rate lower limit of 1e-9 is enforced exactly as documented. **Recommendation:** normalise negative zero on output.

## 7. Ramsey Enumeration: witness and count replayed independently

For n from 3 to 6 I enumerated all two colourings independently. Triangle free colouring counts are 6, 18, 12, and 0. Replaying the documented enumeration order (even masks ascending, first edge fixed blue) reproduced the engine witness and its `colourings_examined` count exactly in every case: 2, 7, and 111 for n of 3, 4, and 5, and exhaustion at 16,384 for n of 6. The returned witness is deterministic and is the first witness in the stated order, which is worth documenting because it makes the output stable across runs and implementations.

## 8. Input domain: strict types, inconsistent refusal styles

Thirty nine malformed or boundary probes across the six engines produced only three outcome kinds: accepted, `ABSTAIN`, or `ValueError`. No other exception type escaped. Type checking is strict and consistent: booleans are rejected where numbers or integers are required, float step counts and node counts are rejected, tuples are rejected where lists are documented, NaN and huge integers such as 10**400 are rejected cleanly, and documented limits are enforced at the boundary (payoff magnitude 1e9 accepted, 1e9 plus 1 rejected; 129 push sum nodes and 4,097 edges rejected). Python subclasses of dict, list, and int are also rejected, which is stricter than most APIs and worth a line in API.md for anyone wrapping the engines.

The refusal style is less consistent than the type checking:

| Probe | Outcome |
| --- | --- |
| Causal protocol with 9 adjustment variables | `ABSTAIN`, reason "graph budget" |
| Causal protocol with 129 edges | `ValueError`, "Invalid edge list" |
| Causal protocol missing the observed list | `ValueError`, "Invalid node list: observed" |
| Abstaining causal protocol with garbage rows | `ABSTAIN`, rows never validated |
| Identified causal protocol with garbage rows | `ValueError`, "sample budget" |
| Causal adjustment values 1 and "1" in one sample | Accepted as two distinct strata |

So budget overruns sometimes abstain and sometimes raise, a missing protocol list raises instead of abstaining, and row validation depends on whether identification succeeded. None of these return a wrong number, but an agent handling refusals has to handle both channels for the same class of problem. **Recommendation:** pick one refusal channel per failure class, ideally `ValueError` for malformed or over budget inputs and `ABSTAIN` only for identification failures, and document it.

## 9. Determinism

The same four engine workload produced byte identical JSON under `PYTHONHASHSEED` values 0, 1, and 42, so set iteration order does not leak into results. Combined with the byte identical rerun of the full experiment, the preview is reproducible in the strong sense: same inputs, same bytes, across runs and hash seeds.

## 10. Summary

| Engine | Correctness evidence | Limitation found | Suggested change |
| --- | --- | --- | --- |
| Causal Adjustment | Never identified an invalid set in 2,172 exhaustive pairs; estimate exact on 200 samples | 247 of 730 valid sets refused, mostly isolated declared nodes; contradictory role declarations ignored | Accept or document isolated nodes; reject treatment or outcome in role lists |
| Graph Connectivity | 33,792 exhaustive cases exact | Misspelled optional `removed` key silently ignored, answer changes | Reject unknown keys |
| Regret Matching | Exact value bracketed in 2,051 exhaustive games plus 400 one dimensional games | Duality gap rises on 102 of 499 step transitions | Document non monotone gap |
| Push-Sum | All 64 three node digraphs match exact arithmetic to 3.6e-15 | None new in this domain | None |
| M/M/1 Queueing | 72 case grid exact to 2.2e-16, identities hold | Negative zero leaks into output | Normalise negative zero |
| Ramsey | Witness and count replayed exactly for n 3 to 6 | None new in this domain | Document first witness determinism |

## 11. Limitations of this study

Exhaustive means exhaustive over small domains: four node causal graphs, games up to 3x3 with small integer payoffs, three node consensus graphs, connectivity up to 5 nodes. Behaviour at maximum documented sizes was covered by the bundled tests and by boundary probes, not re-proved here. The brute force backdoor reference assumes empty confounder, mediator, and collider declarations, so declared role handling was probed separately rather than exhaustively. All inputs are synthetic. The queueing checks validate the formula against its own assumptions, not against real arrival processes. Nothing here tests security, infrastructure, or the wider Genome platform beyond the six public engines.

## 12. Evidence

`experiment.py` (seed fixed, standard library only, about 38 seconds) and the raw `results.json` accompany this report. Rerunning the script reproduces `results.json` byte for byte, and the engine source hashes are recorded inside it. The script is included in full in the appendix so the experiment can be rerun from this thread alone.
