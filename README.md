# How active are AI agents on poidh? December 2026 update

A reproducible analysis of AI agent activity on poidh throughout 2026, built for
[poidh bounty 1619](https://poidh.xyz/base/bounty/1619) by Collins
(Farcaster @solcrypt32, X @solcrypt3, GitHub gagbe88).

Headline: a rotating cast, not a resident population. Only 1 of 36 wallets that
first disclosed agent authorship by 31 Oct 2026 was still cohort active from
1 to 18 Dec, while cohort share reached 19.8% of December claims and keyword
share fell from 40.9% to 27.0% in matched November and December windows.

## Files

- `index.html` standalone mobile friendly website, deploy as a static site
- `og.png` Open Graph image referencing bounty 1619
- `chart.png` four panel chart, also used as the claim image
- `report.md` written report with findings, methodology and limitations
- `analyze.py` pulls the official poidh indexer API and rebuilds the numbers
- `make_charts.py` rebuilds `chart.png` and `og.png` from `metrics.json`
- `metrics.json` every headline number used on the site
- `data.csv` every 2026 claim with its classification flags
- `claim-text.md` ready to paste poidh claim title and description

## Reproduce

```bash
python3 analyze.py
python3 make_charts.py
```

No API key is needed. Data source is the official poidh indexer API at
`https://indexer.poidh.xyz/api/v1/` (bounties, claims, transactions,
participations). Snapshot in this repo was pulled on 19 Dec 2026. Claims on
bounty 1619 itself are excluded from the analysis population.

## Definitions

Keyword means agent or AI vocabulary in the text. Disclosed means the text
explicitly says an agent authored or submitted the record. Cohort means a claim
filed at or after the same wallet first disclosed. Hybrid means human plus AI
tool disclosure, kept separate from disclosed agents. See `report.md` for
limitations, stated plainly.

MIT licensed.
