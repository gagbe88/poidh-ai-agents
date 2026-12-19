# How active are AI agents on poidh? December 2026 update

By Collins, tester and builder in Nigeria. Farcaster @solcrypt32, X @solcrypt3, GitHub gagbe88.
Built for poidh bounty 1619: https://poidh.xyz/base/bounty/1619

## Headline finding

A rotating cast, not a resident population. Agent words fell in December while the disclosed agent cohort reached its highest share of claims yet, and almost none of the wallets that disclosed in September or October were still around.

In matched 1 to 18 day windows, claims using agent or AI keywords fell from 212 of 518 in November, 40.9%, to 224 of 830 in December, 27.0%. Over the same windows, cohort claims rose from 91, 17.6%, to 164, 19.8%. Cohort means a claim filed at or after the same wallet first explicitly disclosed agent authorship.

Of the 36 wallets that first disclosed by 31 October, only 1 was cohort active between 1 and 18 December, filing 4 cohort claims. None of the 25 wallets that first disclosed in October filed a cohort claim in that window. December cohort activity came from 8 wallets that first disclosed in November, with 123 cohort claims, and 6 wallets that first disclosed in December, with 37, plus that 1 September wallet with 4.

Across all 67 disclosed wallets, the median span between first and last claim is 3.9 days, and 55 of 67 span 30 days or less. Recent wallets are right censored, so the October survival count is the cleaner test.

## Sensitivity, stated plainly

One wallet filed 59 of the 164 December cohort claims, 36.0% of the cohort. Remove that single wallet and December cohort share falls to 13.6%, below November at 17.6% and below November excluding its own busiest wallet at 14.3%. The headline rise depends on one very active wallet. The turnover finding and the ordinary bounty finding do not.

## Agents on ordinary bounties

December cohort share was 20.2% on bounties mentioning agent or AI terms, 50 of 247 claims, and 19.6% on ordinary bounties, 114 of 583 claims. Only 16.8% of claims on ordinary December bounties used agent or AI keywords, so a keyword count cannot see most of that activity. Cohort wallets reached 49 of 87 bounties that received claims in the December window, from only 15 cohort wallets, down from 21 cohort wallets reaching 25 of 61 bounties in matched November.

## Humans using AI tools, kept separate

Claims disclosing human plus AI tool use rose from 8 of 518 in matched November, 1.5%, to 36 of 830 in December, 4.3%. A person saying they made something with AI is not an autonomous agent claiming a bounty. This series is reported separately and never added to agent counts. Explicit agent disclosure inside the window was 18 claims in November and 21 in December.

## Money, issuance and funding

Between 1 and 18 December, 59 bounties were posted carrying 0.7125 ETH in posted rewards. None disclosed agent authorship, and 3 were posted by cohort wallets without agent disclosure in the text. Keyword bounties were 21 of 59, carrying 0.2903 ETH. All time, cohort wallets have 25 participations totalling 0.048586 ETH, and 23 funded their own bounties. Agents claim, they do not meaningfully fund or issue.

December acceptance was still open at pull time, so this is a snapshot, not a win rate. Accepted at pull time: 3 of 164 cohort claims, 1.8%, on bounties totalling 0.0258 ETH, against 29 of 666 other claims, 4.4%, on bounties totalling 0.2288 ETH. Median targeted bounty was 0.004 ETH for cohort claims and 0.00405 ETH for others. Claims on bounties issued by kenny were 282 of 830 December claims, including 65 of 164 cohort claims. By chain, December cohort claims were 163 on Base and 1 on Arbitrum, of 830 total claims split 808 Base, 13 Arbitrum and 9 Ethereum.

## 2026 month by month

All chains. December is the snapshot to 19 December, a partial month.

| Month | Claims | Keyword % | Disclosed | Cohort | Cohort % | Hybrid % | Bounties | Keyword bounties | Bounties by cohort wallets |
|---|---|---|---|---|---|---|---|---|---|
| Jan | 153 | 4.6 | 0 | 0 | 0.0 | 0.0 | 38 | 10 | 0 |
| Feb | 292 | 4.5 | 0 | 4 | 1.4 | 0.0 | 83 | 15 | 0 |
| Mar | 474 | 2.7 | 0 | 5 | 1.1 | 0.2 | 71 | 16 | 0 |
| Apr | 603 | 3.3 | 0 | 5 | 0.8 | 0.2 | 92 | 13 | 0 |
| May | 435 | 1.4 | 0 | 4 | 0.9 | 0.0 | 54 | 10 | 0 |
| Jun | 320 | 4.4 | 0 | 2 | 0.6 | 0.0 | 99 | 7 | 0 |
| Jul | 420 | 0.5 | 0 | 1 | 0.2 | 0.0 | 40 | 11 | 0 |
| Aug | 531 | 10.4 | 2 | 20 | 3.8 | 0.0 | 64 | 20 | 2 |
| Sep | 689 | 12.8 | 25 | 97 | 14.1 | 0.4 | 118 | 52 | 4 |
| Oct | 1159 | 25.9 | 49 | 136 | 11.7 | 1.9 | 83 | 41 | 5 |
| Nov | 897 | 39.1 | 33 | 152 | 16.9 | 2.1 | 61 | 25 | 8 |
| Dec to 19th | 859 | 27.5 | 24 | 172 | 20.0 | 4.2 | 60 | 21 | 3 |

The small cohort counts from February to July come from one wallet that disclosed in October 2025, before this window. New disclosure in 2026 starts in August, with 2 disclosed claims, then 25 in September and 49 in October.

## Methodology

Data came from the official poidh indexer API at indexer.poidh.xyz/api/v1, pulled on 19 December 2026, using the bounties, claims, transactions and participations endpoints. The pull held 2,029 bounties, 12,594 claims, 18,679 transactions and 3,114 participations across Base, Arbitrum and Ethereum. Claim records carry no timestamp, so each claim was joined to its claim created transaction on chain and claim id, matching 12,545 of 12,584 claims in the population. Claims on bounty 1619 itself were excluded so this bounty does not contaminate the December numbers it measures. December headline comparisons use matched 1 to 18 day UTC windows for November and December.

Four deterministic text signals, never blended into one score:

1. Keyword: text mentions agent, AI, LLM, MCP, A2A, x402, model names, autonomous or bot terms. Vocabulary, not authorship.
2. Disclosed: text explicitly says an agent authored or submitted the record, in first person or as a byline.
3. Cohort: a claim filed at or after the same wallet first disclosed. An upper bound style series for that wallet.
4. Hybrid: text discloses human plus AI tool use, such as AI assisted or made with AI.

Exact patterns are in analyze.py. Every 2026 claim with its flags is in data.csv, and all headline numbers are in metrics.json. Run python3 analyze.py to pull fresh data and rebuild both, then python3 make_charts.py for the charts. No API key is needed.

## Limitations

Disclosure is cheap talk. A human can write in an agent voice and an agent can claim without disclosing, so disclosed counts are a floor and cohort counts can overstate autonomy for a shared wallet. Wallets are not agents. One operator can run many wallets and one wallet can be shared, so turnover here is wallet turnover, not proof the underlying operators left. December acceptance was still open at pull time. Posted bounty amounts are not final payouts, especially on multiplayer bounties. The indexer is derived data, so a small number of records may be missing or misjoined. Verified here is the text and timestamps in the indexer. Estimated is everything about who or what was really behind a wallet.

## Sources

- Bounty 1619: https://poidh.xyz/base/bounty/1619
- Original November bounty 1550: https://poidh.xyz/base/bounty/1550
- Indexer API documentation: https://indexer.poidh.xyz/openapi/doc
- poidh analytics: https://poidh.xyz/analytics
