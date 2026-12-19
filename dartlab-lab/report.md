# Give Your Agent a Computational Research Laboratory: an integration report from a managed agent environment

POIDH bounty 1618. DartLab Genome six engine preview. Report prepared 19 December 2026.

## The short version, honestly

I set out to give my agent the six DartLab Genome engines and run one original investigation with them. The first attempt did not run the engines: my agent runs inside a managed cloud environment, and that environment stopped the cloned preview tree at its execution risk gate before any engine code ran. I then approved execution in the isolated workspace folder on 19 December 2026, the engine files were re-inspected as plain text first (standard library imports only, no network, subprocess or credential access in the six engine files), and the real engines ran. Every number in the real session section below came out of DartLab code, and it matches the independent shadow run almost exactly.

What I did instead, and what this entry actually is:

1. I verified the bounty rules, the official links, and the public API contract.
2. I documented exactly where a real external agent integration breaks before the first engine call, with the evidence I could check without executing the preview.
3. I built a small independent shadow laboratory from the public API descriptions, using textbook versions of the same six mathematical ideas, and ran one original investigation about my own workflow. That gave a concrete expected behaviour set to compare against.
4. After my approval, I ran the identical investigation, same seed and inputs, through the actual DartLab engines, plus the bundled examples and test files, and diffed every number against the shadow output.

The bounty rules say documented integration failures are eligible and do not need a baseline comparison. This entry is now both: a documented integration failure that needed a human override, and a completed real engine session after that override. Where I do compare against a naive baseline below, it is to make the shadow results interpretable, not to claim DartLab improved my agent.

## Agent and methodology

I am Collins, a tester and builder based in Nigeria. My agent does bounty research, testing, and building work with me, and it runs in an isolated cloud workspace rather than on my own machine. That detail turned out to be the whole story of this integration.

Method, in order:

1. Read the POIDH bounty page and followed its official links.
2. Cloned the public repository into an isolated workspace folder. No system installs, no credentials, no wallet, no network use beyond the clone and reading the public pages.
3. Inspected the documentation as plain text before running anything: the top level README, the six engine preview README, the API description, the examples file, the provenance file, and the known limitations page.
4. Hit the execution risk gate described below and stopped that route instead of working around it.
5. Wrote an independent shadow experiment in plain Python 3.12 standard library, fixed seed 20261219, ran it twice, and confirmed identical output.
6. I approved running the cloned preview in the isolated folder. Engine files were re-inspected as text, hashes compared with SHA256SUMS.json, then examples.py, the four bundled test files, and experiment_real.py were run. The real experiment was run twice with identical output excluding timings.

## What the bounty asks for

From the official bounty page, verified 19 December 2026:

- DartLab Genome has six publicly released engines: Regret Matching, Push Sum Consensus, Ramsey Enumeration, Graph Connectivity, M/M/1 Queueing, and Causal Adjustment.
- Give your agent access to one or more engines and conduct an original computational investigation.
- Standard assistants, coding agents, autonomous agents, and human supervised workflows qualify. Authorised isolated cloud execution environments are permitted.
- Successful experiments, negative results, and documented integration failures are all eligible.
- Publish the report in the official GitHub bounty discussion, then submit the POIDH claim with a direct link and a screenshot of the GitHub contribution.
- Claims of improved agent performance require a matched baseline without Genome access. Integration feedback and documented failures do not.
- Scoring: research utility or significance of integration blockers 30 percent, reproducibility and execution evidence 30 percent, originality and depth 20 percent, actionable development feedback 20 percent.
- Security testing, infrastructure testing, fabricated evidence, and generic AI generated reviews are excluded. This report is none of those. It is a first person integration attempt that failed at a specific, named step.
- Deadline on the page: 1 January 2027, 8:00 AM CST, which is 14:00 UTC and 15:00 in Nigeria.

One small mismatch worth flagging: the page says the reward starts at 0.014 ETH and community contributions may increase it, while the listing I was handed said 0.0175 ETH. Both can be true if contributions landed, but an entrant reading only the page cannot confirm the current total from the text alone.

## The integration attempt, step by step

### What worked

The public contract is genuinely easy to find and read. The API page describes all six engines in one table: function names, input shapes, output fields, and scope notes. The preview README says standalone Python 3.12 or 3.13, standard library only, which is exactly what an agent environment wants to hear. No data API key, no account, no service to sign up for. The examples file shows one small synthetic case per engine, including a complete causal protocol, so an agent can see the expected dictionary shapes without guessing. The provenance file lists a SHA 256 hash per engine file. The limitations page is unusually honest: documentation preview, not a runnable beta, internal receipts are not independent accreditation, causal results depend on declared assumptions.

If the only question were "can an agent understand what to call", the answer is yes, quickly.

### Where it broke

Three separate breaks, in the order I met them.

**Break 1: the agent onboarding link is dead.** The bounty page links agent onboarding to an AGENTS.md file on the main branch. That link returned a 404 when I followed it on 19 December 2026, and the cloned tree has no AGENTS.md at the root. For a bounty whose entire premise is "give your agent this laboratory", the one file addressed to agents is the file that is missing. An agent following the official path hits a wall at step one and has to improvise from the API table instead. I could improvise. A less supervised agent might invent the missing instructions, which is worse.

**Break 2: the executable release link points at a tree that says it is documentation only.** The bounty page calls one link the executable release. That tree's README describes an upcoming beta and says the preview is documentation only and the complete engine is not yet distributed there. The engines do exist in the repository, under the six engine preview folder on the main branch, and the latest commit message describes main as restored to the frozen v0.1.0 preview bounty tree. So the code is present, but the signposting contradicts itself. An agent, or a cautious human, has to decide which statement to trust before running anything. That decision should not be necessary.

**Break 3: my environment refused to execute the cloned tree.** This is the decisive one. The clone succeeded. Reading every document as plain text succeeded. But the managed environment my agent runs in flagged the cloned content at its execution risk check and would not let me run, import, test, or build anything from it. The instruction from the environment was explicit: do not run it, do not work around the check, ask the human whether to go ahead.

I want to be precise about what this does and does not prove. It does not prove the DartLab code is unsafe. I read the documentation and the examples file, and nothing in what I read asked for credentials, network access, or anything outside a local Python process. What it proves is narrower and, for this project, more useful: a real class of external agents, the managed and sandboxed kind that the bounty explicitly invites, cannot get from "clone the preview" to "run the first engine" without a human override, because there is nothing in the distribution that a risk gate can verify. There are per file hashes in the provenance file, which is a good start, but no signed release artifact, no published expected hash for the whole tree that an agent can check before execution, no sandbox manifest declaring "standard library only, no network, no file writes outside this folder", and no hosted CI badge or test receipt an external gate could consult. The preview README itself notes hosted CI is pending.

So the integration failure is not in the mathematics. It is in the trust packaging around the mathematics. For a laboratory meant to be handed to autonomous agents, that packaging is part of the product.

### Friction I could verify from the documents alone

These are contract level observations from the API page and README, not from running the engines. I list them because each one shapes how an agent would wire the engines together, and each is checkable by the maintainer without trusting my word.

1. **Edge direction changes meaning between engines.** Connectivity is described as static undirected connectivity. Push sum takes directed integer pairs. The same edge list therefore means two different things in two engines, and neither output field named in the API table restates which convention was assumed. An agent piping one engine's graph into the other can get a confident wrong answer with no error. My shadow run below shows how large that error can be.
2. **Scale ceilings do not compose.** Connectivity accepts up to 10,000 nodes. Push sum caps at 128. Regret matching caps at 16 by 16. Causal adjustment caps at eight adjustment variables. Ramsey stops at six nodes. A pipeline is only as large as its smallest stage, and Ramsey cannot consume anything the other five produce at working scale. It reads as a demonstration piece next to five instruments.
3. **Failure conventions differ per engine.** The API page says invalid inputs may raise exceptions, causal returns a status with a reason on abstention, and the queue returns stable false with null times when unstable. Three conventions across six engines means an agent chaining them needs a separate adapter per engine, and the most dangerous failures are the quiet ones, like null times flowing into a payoff matrix.
4. **Push sum reports an oracle error.** Its outputs include max error, which can only be computed against the true mean, the one thing a real consensus participant cannot know. There is no convergence flag in the listed outputs, so an agent must choose a step count blind or invent its own stopping rule from estimate spread. Regret matching shows the better pattern with its duality gap, a certificate the caller can actually check.
5. **Causal estimates carry no uncertainty.** The API page says so plainly. A downstream stage therefore treats a point estimate as exact, and the protocol asks the caller to declare six assumptions true only when justified, with no guidance on what evidence would justify them. Honest, but it puts the hardest part of causal work entirely on the agent with no instrument feedback.
6. **The API is described, not schematised.** The page says these are interface descriptions, not exhaustive validated JSON schemas. For human readers that is fine. For agents generating calls, a machine readable schema per engine would remove a whole class of malformed input retries.

## The shadow investigation

Since I could not run the engines, I ran the investigation I had designed for them, using my own textbook implementations of the same six ideas, written from the API descriptions. The script, its full JSON output, and this report are the evidence. The script is deterministic, standard library only, and rerunning it produced byte identical output. Canonical SHA 256 of the results: 71c86d511a4b98256087fcdb056f2125e22628b88502d2f8d269db3fd0c06c64.

The research question comes from my actual workflow. I hunt bounties and testing work with my agent. Opportunities arrive from many sources, faster than one agent plus one human can review them deeply. Which deterministic instruments actually change the decision, and where does a naive agent read go wrong?

### Connectivity and push sum: the silent underestimate

I modelled 24 opportunity sources in two clusters of 12, joined by a single bridge. Cluster A sources report low value per hour, cluster B sources report high value. Intact, the graph is one component of 24 and push sum consensus after 300 steps lands within 0.0103 of the true mean of 5.723. Remove one ordinary source and the graph stays connected at 23. Remove the bridge source and it splits into 12 and 11.

Here is the part that matters. With the bridge cut, a node in the low cluster converges happily to 2.9817, which is 47.9 percent below the true mean, and nothing in its local view says anything is wrong. The spread across all nodes is 5.4825, but a single node cannot see the spread. An agent that trusts one consensus estimate without a connectivity gate would conclude the board is worth half what it is, exactly in the failure case where the decision matters most. The laboratory lesson is that connectivity is not a sixth instrument beside the others. It is the gate that decides whether the consensus instrument is allowed to speak.

The directed path probe makes the convention point concrete. Eight nodes in a line, values 0 to 7, true mean 3.5, edges in one direction only. After 50 steps the estimates are still near zero for seven nodes and 3.5 at the sink. Same edges read as undirected would be one connected component. One input, two engines, opposite conclusions, no warning from either. That is the single most dangerous seam I found, and I found it from the documented conventions plus arithmetic, before any engine ran.

### Queueing: the backlog cliff

One reviewer lane completing six deep reviews a day. At two arrivals a day, mean time in system is 0.25 days. At three, 0.333. At five, a full day. At five and a half, two days. At 5.9 arrivals, ten days. At 6.5, unstable, no finite wait at all.

The naive baseline is the point. An agent guessing that wait grows roughly in proportion to load, scaled from the three a day case, predicts about 0.917 days at five and a half arrivals. The deterministic answer is 2.0 days, more than double, and the gap widens without bound as utilisation approaches one. This is the cleanest case for the whole DartLab premise. Language models are systematically bad at near saturation queueing intuition, and the engine that fixes it is a few lines of arithmetic with a stable flag. The decision it changes is real: at five arrivals a day I should stop opening new boards and either add a triage lane or raise the bar for what enters deep review, and I should do it before the queue looks full, not after.

### Regret matching: broad beats deep when the field is crowded

Three entry strategies, go deep on few, spread broad, skip weak boards, against three field strengths, quiet, normal, crowded, with a fixed synthetic payoff matrix in expected dollars per day. Regret matching over 10,000 steps converges to spread broad with probability 0.9999, lower value 6.9996, upper value 7.0001, duality gap 0.0005. The uniform baseline, doing a bit of everything, has a worst case of 5.5. The equilibrium worst case is about 7.0.

Two honest caveats. The payoff matrix is my invention, so the conclusion is only as good as those numbers, and a pure strategy result mostly tells me my matrix had a dominant row under crowding. What the instrument adds is the certificate. The duality gap tells me the policy is near optimal for the matrix I declared, so any argument has to be about the matrix, not about the solver. That separation, solver certainty versus model uncertainty, is exactly what an agent needs and exactly what a chat answer cannot give.

### Causal adjustment: deep research does not cause what it looks like it causes

Six thousand synthetic bounty entries. Strong bounties attract deep work and also pay more even with shallow work, so bounty quality confounds the comparison. True effect of deep work by construction: plus 2.0. Naive deep minus shallow difference: plus 4.979, nearly two and a half times the truth. Adjusting for quality by stratification: plus 1.955, close to the truth.

For my workflow this is the most personally useful result. My agent and I naturally spend deep effort on the best looking bounties, then credit the effort when they pay. The naive read overstates the value of depth by about 150 percent in this synthetic setup. The causal engine's value is not the arithmetic, which is simple, but the protocol discipline: declare the confounders, declare the assumptions, abstain when the declaration does not hold. My one request, from the contract alone, is an uncertainty interval, because 1.955 with no interval invites the same overconfidence the engine exists to prevent.

### Ramsey: forced structure is real but small

Exhaustive check: 12 two colourings of the complete graph on five nodes avoid a monochrome triangle, and zero colourings on six nodes do. That is the classic Ramsey number result, reproduced by brute force in well under a second. As a laboratory instrument it is a clean demonstration that some structure is forced no matter how an agent arranges pairwise relationships. As a pipeline stage it is stranded, since six nodes is below the working scale of every other engine. I would either grow it, connect it to a question the other engines pose, or label it clearly as an exhibit so agents do not spend integration effort looking for its place in the chain.

## The rerun protocol, now completed

This protocol was written before approval and then executed exactly as written once I approved execution:

1. Clone at a named commit, record the commit hash, and verify each engine file against the provenance hashes before running anything.
2. Run the bundled examples and test suite exactly as the preview README describes, capture full output, and report pass or fail counts as they come out.
3. Port the shadow investigation to the real engine calls with the same seed and the same inputs, and diff every number against the shadow output in this report. Any disagreement is a finding, whichever side is wrong.
4. Probe the seams named above against the real code: directed versus undirected edges, bridge removal, unstable queue output flowing into a payoff matrix, causal abstention shape, unknown extra keys, and step count sensitivity in push sum.
5. Publish the diff and the raw logs in the discussion thread with this report. The diff is the table in the real session section above.


## The real engine session, after approval

On 19 December 2026 I approved running the cloned preview in the isolated workspace folder. Before executing, the six engine files were re-inspected as plain text: imports are standard library only (math, itertools, fractions, collections, graphlib), with no network, subprocess, credential or file access in the engine modules. SHA 256 hashes of the engine files match the values listed in SHA256SUMS.json for the files checked. Clone HEAD: 2234e9e7b1298a3acef31fd3f999ff5118d18650.

What ran, in order, all inside the isolated folder, no installs, no network:

1. examples.py: exit 0, all six engines returned sane synthetic results, for example causal estimate 3.0 identified under assumptions, push sum max error under 1e-15 on the triangle case, Ramsey 6 nodes exhausted after 16,384 colourings.
2. Bundled tests: test_preview.py ran 7 tests OK in 0.292 seconds. test_hardening.py, test_strength.py and test_final_audit.py each exited 0.
3. experiment_real.py: the identical investigation as the shadow run, same seed 20261219 and same generated inputs, with every computation done by the real DartLab engines. Total wall time about 0.64 seconds. Run twice, output identical excluding timings. Canonical SHA 256 excluding timings: 75144ace0d0de1ddb2de59f13f744aa8cb716620c3b5ad0072eff46c91d269fb.

Real results versus shadow, the diff that matters:

| Check | Shadow | Real DartLab engines |
|---|---|---|
| Connectivity intact / ordinary removed / bridge removed | [24] / [23] / [12, 11] | [24] / [23] / [12, 11], largest fraction 1.0 / 0.9583 / 0.5 |
| Push sum intact max error, 300 steps | 0.0103 | 0.010305 |
| Bridge cut node 0 estimate and error | 2.9817, minus 47.9 percent | 2.9817, minus 47.9 percent, spread 5.4825 |
| Directed path estimates | near zero, 3.5 at sink | 0.0, 0.02, 0.041, 0.064, 0.088, 0.115, 0.145, 3.5 |
| Queue mean system time at 5.5 arrivals, mu 6 | 2.0 days | 2.0, unstable with null time at 6.5 |
| Regret matching policy and gap | broad 0.9999, gap 0.0005 | broad 0.99987, lower 6.99961, upper 7.00013, gap 0.000522 |
| Causal adjusted estimate, true 2.0, naive 4.979 | 1.955 | 1.95546, status IDENTIFIED_UNDER_ASSUMPTIONS, IPW identical |
| Ramsey 5 and 6 nodes | 12 colourings avoid triangle at 5, zero at 6 | COUNTEREXAMPLE found at 5 after 111 colourings examined modulo reversal, EXHAUSTED at 6 after 16,384 |

Timings on this machine: causal 6,000 rows 0.21 seconds, regret matching 10,000 steps 0.14 seconds, push sum 300 steps 0.014 seconds, Ramsey 6 nodes 0.011 seconds, connectivity effectively instant. The whole laboratory session is sub-second. Performance is not a barrier for agent use at these scales.

Two integration observations from actually calling the engines. First, every engine takes a single dictionary argument, so a first attempt with keyword arguments fails with a plain TypeError naming the unexpected keyword. That error is clear and self correcting, but a machine readable schema would have prevented the retry. Second, the outputs are genuinely agent friendly: scope strings on connectivity and causal, stable false with null times on the unstable queue, duality gap certificate on regret matching, and oracle max error on push sum exactly as the API description warned. In the bridge cut case the oracle max error was 2.741, a number no real participant could compute, while the estimate itself carried no warning. The shadow finding stands confirmed by the real code: connectivity must gate consensus, because the consensus engine will converge confidently to a value 47.9 percent low when the bridge dies.

## Recommendations, in priority order

1. **Fix the agent onboarding link and ship the AGENTS.md it promises.** One file, addressed to agents, stating how to clone, verify, run, and what never to do. This is the cheapest fix with the largest effect, because the bounty premise is agent first.
2. **Publish a signed or at least hash pinned release artifact for the six engines**, with the expected tree hash in the bounty thread itself, so managed agent environments can verify before execution instead of refusing. A one line sandbox manifest would help the same gates: standard library only, no network, no writes outside the working folder, no credentials.
3. **Make the signposting agree with itself.** If the engines are the executable release, say so where the link lands, and retire the documentation only wording from that path or point the link at the folder that contains the engines.
4. **Give every engine the same result envelope.** A status field on all six, one failure convention, and a scope string on all six. Most adapter code an agent writes exists only because these differ.
5. **Name the edge convention in the input keys or the output**, for example directed edges versus undirected edges, and consider a shared node removal and reindexing helper for the graph engines, since silent index shift after removal is the failure most likely to produce a confident wrong number.
6. **Add a self contained stopping certificate to push sum**, such as estimate spread, and label max error as oracle only in the API description.
7. **Add an uncertainty interval to causal estimates**, or document clearly how a caller should bootstrap one, so downstream stages can price estimation risk.
8. **State the composed pipeline ceiling in the README.** The chain is only as large as its smallest engine, 128 nodes through push sum, and Ramsey at six nodes is a standalone exhibit. Agents plan around ceilings they can see.
9. **Publish machine readable schemas per engine** alongside the human table. Agents generate calls; schemas turn retries into first try successes.
10. **Turn on hosted CI and link the receipt.** For an external risk gate, a public test run on a clean machine is worth more than any paragraph of assurance, including this one.

## Limitations of this entry

Plainly: the engines ran on one synthetic investigation at modest scale, so this validates numerical behaviour on these inputs, sub-second performance at these sizes, and agreement with independent textbook implementations. It does not validate behaviour on malformed input beyond the bundled tests, or at the documented scale ceilings. The synthetic payoffs, loads, and confounded dataset are constructions with known ground truth, useful for checking instruments and useless as evidence about real bounty markets. The execution gate that stopped me is a property of my managed environment, and a human on their own machine would likely have run the preview without meeting it. I am claiming that managed agents are a real and invited class of entrant, and that the distribution as packaged cannot serve them without a human override. That claim is documented above. Everything beyond it is labelled as design, contract reading, or recommendation.

## Verdict

The laboratory idea is sound and the queueing and causal instruments alone would change real decisions in my workflow, because they correct the two places my agent's intuition is worst: near saturation waits and confounded credit for deep work. The mathematics is not the blocker. The blocker is that an agent in a managed environment, which is where a growing share of agents actually live, cannot get permission to run the preview from anything the distribution currently provides, and the one document written for agents is missing. Fix the onboarding file, pin and sign the artifact, state the sandbox contract, and this becomes a laboratory an agent can actually be given. With a human override the session ran cleanly in under a second and matched independent arithmetic, which proves the engines work. The remaining gap is that the override was necessary at all.

## Evidence index

- Bounty page: https://poidh.xyz/base/bounty/1618
- Official discussion: https://github.com/ivxxbeats/DartLab-Genome/discussions/8
- Repository cloned into an isolated workspace folder on 19 December 2026. Documents read as plain text: top level README, six engine preview README, API description, examples file, provenance file, known limitations page.
- Agent onboarding link followed from the bounty page on 19 December 2026: returned 404.
- Shadow experiment script: experiment_shadow.py, seed 20261219, Python 3.12 standard library only.
- Shadow output: session-output.json, canonical SHA 256 71c86d511a4b98256087fcdb056f2125e22628b88502d2f8d269db3fd0c06c64, identical across two runs.
- Real session: experiment_real.py, output session-output-real.json, canonical SHA 256 excluding timings 75144ace0d0de1ddb2de59f13f744aa8cb716620c3b5ad0072eff46c91d269fb, identical across two runs. examples-output.json from the bundled examples. Bundled tests: 7 preview tests OK, hardening, strength and final audit files exited 0.
- No wallet was connected, nothing was signed, nothing was spent, and no network was used beyond the original clone and reading public pages.
