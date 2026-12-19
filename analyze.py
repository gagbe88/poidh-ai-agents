#!/usr/bin/env python3
"""Reproducible analysis of AI agent activity on poidh, 2026 to 18 Dec.

Source: official poidh indexer API https://indexer.poidh.xyz/api/v1/
Endpoints used: /bounties /claims /transactions /participations (limit=100 pages).
Claim timestamps come from joining claims to "claim created" transactions
on (chainId, claimId), because claim records carry no timestamp.

Definitions (text only, deterministic, auditable):
  keyword   claim or bounty text mentions agent/AI/LLM/MCP/A2A/x402/model/bot terms.
            This measures vocabulary, not authorship.
  disclosed text explicitly says an agent authored or submitted the record
            (first person agent identity, or an agent byline). See DISC_PATTERNS.
  cohort    a claim filed at or after the same wallet's first disclosed claim.
            This is an upper bound style series for that wallet, not proof that
            every later claim was autonomous. A wallet can be shared.
  hybrid    text discloses human plus AI tool use (AI assisted, made with AI,
            human reviewed and similar). Kept separate from disclosed agents.
Claims on bounty 1619 itself are excluded so this bounty does not contaminate
the December numbers it is measuring.

Usage:
  python3 analyze.py                 fetch live data, write metrics.json + data.csv
  python3 analyze.py --raw-dir DIR   reuse cached bounties/claims/transactions/
                                     participations JSON files in DIR
"""
import argparse, collections, csv, datetime, json, os, re, statistics, sys, time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://indexer.poidh.xyz/api/v1"
UTC = datetime.timezone.utc
EXCLUDE_BOUNTY = (8453, 1619)
KENNY = "0x10fc964ef70c8467cd8c53e9ed9347422adf96a8"

KW = re.compile(r"\b(agents?|agentic|ai|llms?|mcp|a2a|x402|claude|gpt|chatgpt|openclaw|autonomous|bots?)\b", re.I)
DISC_PATTERNS = [
    r"\bi(?:'m| am)\s+(?:an?\s+)?(?:autonomous\s+)?(?:ai\s+)?(?:agent|bot)\b",
    r"\bi(?:'m| am)\s+[\w\-]{2,30}(?:\s+[\w\-]{2,30})?,\s+an?\s+(?:autonomous\s+)?(?:ai\s+)?agent\b",
    r"\b(?:submitted|created|built|made|written|posted|generated|produced|authored|claimed|completed|prepared|filed)\s+by\s+(?:an?\s+)?(?:autonomous\s+)?(?:ai\s+)?(?:agent|bot)\b",
    r"\bas an (?:autonomous\s+)?(?:ai\s+)?(?:agent|bot)\b",
    r"\bagent disclosure\b",
    r"\bdisclosure:\s*(?:i(?:'m| am)|this (?:claim|submission|entry) was|submitted by|created by|made by).{0,50}\bagent\b",
    r"\b(?:this|the) (?:claim|submission|entry|bounty) (?:was |is )?(?:submitted|created|built|made|written|posted|generated|authored|filed) by\b.{0,40}\bagent\b",
    r"\b(?:operated|run|managed|judged) by an? (?:autonomous\s+)?(?:ai\s+)?agent\b",
    r"\bfrom an agent who\b",
    r"\bai agent (?:submitted|created|built|made|wrote|posted|claiming|here|reporting)\b",
    r"\b(?:posted|made) by [\w\- ]{1,30}, an? (?:autonomous\s+)?(?:ai\s+)?agent\b",
]
DISC_RE = [re.compile(p, re.I) for p in DISC_PATTERNS]
HYBRID = re.compile(
    r"(\bai[- ]assisted\b|\bassisted by ai\b|\bmade with ai\b|\bgenerated with (?:ai|claude|chatgpt|gpt)"
    r"|\bcreated with (?:ai|claude|chatgpt|gpt)|\busing ai tools\b|\bwith ai assistance\b"
    r"|\bhuman (?:reviewed|edited|approved|operator|in the loop)\b"
    r"|\breviewed (?:and edited )?by (?:a |the )?human\b|\bedited and approved\b"
    r"|\bat a human.s direction\b|\bdrafted by an ai agent.{0,80}human\b)", re.I)


def disc_match(text):
    for r in DISC_RE:
        m = r.search(text)
        if m:
            return m.group(0)
    return None


def fetch_page(args):
    path, offset = args
    url = f"{BASE}/{path}?limit=100&offset={offset}"
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "poidh-1619-analysis/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except Exception:
            time.sleep(2 + attempt * 2)
    raise RuntimeError(url)


def fetch_all(path, approx_max):
    offsets = list(range(0, approx_max, 100))
    rows = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for page in ex.map(fetch_page, [(path, o) for o in offsets]):
            rows += page
    seen, uniq = set(), []
    for r in rows:
        k = json.dumps(r, sort_keys=True)
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    return uniq


def load(raw_dir):
    if raw_dir:
        return {name: json.load(open(os.path.join(raw_dir, name + ".json")))
                for name in ["bounties", "claims", "transactions", "participations"]}
    return {
        "bounties": fetch_all("bounties", 3000),
        "claims": fetch_all("claims", 14000),
        "transactions": fetch_all("transactions", 22000),
        "participations": fetch_all("participations", 4000),
    }


def pct(n, d):
    return round(100 * n / d, 1) if d else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default=None)
    ap.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()
    data = load(args.raw_dir)
    bounties, claims, txs, parts = data["bounties"], data["claims"], data["transactions"], data["participations"]

    claim_ts = {(t["chainId"], t["claimId"]): t["timestamp"] for t in txs if t["action"] == "claim created"}
    bmap = {(b["chainId"], b["id"]): b for b in bounties}
    for b in bounties:
        b["dt"] = datetime.datetime.fromtimestamp(b["createdAt"], UTC)
        b["text"] = b["title"] + "\n" + (b["description"] or "")
        b["kw"] = bool(KW.search(b["text"]))
        b["disc"] = bool(disc_match(b["text"]))

    population = [c for c in claims if (c["chainId"], c["bountyId"]) != EXCLUDE_BOUNTY]
    for c in population:
        c["ts"] = claim_ts.get((c["chainId"], c["id"]))
        c["dt"] = datetime.datetime.fromtimestamp(c["ts"], UTC) if c["ts"] else None
        c["text"] = c["title"] + "\n" + (c["description"] or "")
        c["kw"] = bool(KW.search(c["text"]))
        c["disc"] = bool(disc_match(c["text"]))
        c["hybrid"] = bool(HYBRID.search(c["text"]))

    first_disc = {}
    for c in sorted([c for c in population if c["disc"] and c["ts"]], key=lambda x: x["ts"]):
        first_disc.setdefault(c["issuer"].lower(), c["ts"])
    for c in population:
        c["cohort"] = c["issuer"].lower() in first_disc and bool(c["ts"]) and c["ts"] >= first_disc[c["issuer"].lower()]

    def window(month, last_day=18):
        return [c for c in population if c["dt"] and c["dt"].year == 2026 and c["dt"].month == month and c["dt"].day <= last_day]

    def summarise(cs):
        cohort = [c for c in cs if c["cohort"]]
        return {
            "claims": len(cs),
            "keyword_claims": sum(c["kw"] for c in cs),
            "keyword_pct": pct(sum(c["kw"] for c in cs), len(cs)),
            "disclosed_claims": sum(c["disc"] for c in cs),
            "cohort_claims": len(cohort),
            "cohort_pct": pct(len(cohort), len(cs)),
            "hybrid_claims": sum(c["hybrid"] for c in cs),
            "hybrid_pct": pct(sum(c["hybrid"] for c in cs), len(cs)),
            "wallets": len(set(c["issuer"].lower() for c in cs)),
            "cohort_wallets": len(set(c["issuer"].lower() for c in cohort)),
            "bounties_reached": len(set((c["chainId"], c["bountyId"]) for c in cs)),
            "cohort_bounties_reached": len(set((c["chainId"], c["bountyId"]) for c in cohort)),
            "accepted": sum(bool(c["isAccepted"]) for c in cs),
            "cohort_accepted": sum(bool(c["isAccepted"]) for c in cohort),
        }

    monthly = {}
    for m in range(1, 13):
        cs = [c for c in population if c["dt"] and c["dt"].year == 2026 and c["dt"].month == m]
        bs = [b for b in bounties if b["dt"].year == 2026 and b["dt"].month == m]
        row = summarise(cs)
        row.update({
            "bounties": len(bs),
            "keyword_bounties": sum(b["kw"] for b in bs),
            "disclosed_bounties": sum(b["disc"] for b in bs),
            "bounties_by_cohort_wallets": sum(b["issuer"].lower() in first_disc for b in bs),
            "bounty_eth": round(sum(int(b["amount"]) for b in bs) / 1e18, 4),
        })
        monthly[f"2026-{m:02d}"] = row

    nov, dec = window(11), window(12)
    matched = {"nov_1_18": summarise(nov), "dec_1_18": summarise(dec)}

    # Turnover: who is still cohort active in December, by first disclosure month
    turnover = {}
    for m in range(8, 13):
        ws = {w for w, v in first_disc.items()
              if datetime.datetime.fromtimestamp(v, UTC).strftime("%Y-%m") == f"2026-{m:02d}"}
        turnover[f"2026-{m:02d}"] = {
            "wallets_first_disclosed": len(ws),
            "active_cohort_dec_1_18": len({c["issuer"].lower() for c in dec if c["cohort"] and c["issuer"].lower() in ws}),
            "cohort_claims_dec_1_18": sum(c["cohort"] and c["issuer"].lower() in ws for c in dec),
        }
    disclosed_by_oct = {w for w, v in first_disc.items()
                        if datetime.datetime.fromtimestamp(v, UTC) <= datetime.datetime(2026, 10, 31, 23, 59, tzinfo=UTC)}
    spans = []
    for w in first_disc:
        ts = [c["ts"] for c in population if c["issuer"].lower() == w and c["ts"]]
        if ts:
            spans.append((max(ts) - min(ts)) / 86400)

    # Concentration and sensitivity to the single busiest cohort wallet
    concentration = {}
    for label, cs in [("nov_1_18", nov), ("dec_1_18", dec)]:
        wal = collections.Counter(c["issuer"].lower() for c in cs if c["cohort"])
        top_wallet, top_n = wal.most_common(1)[0]
        rest = [c for c in cs if c["issuer"].lower() != top_wallet]
        concentration[label] = {
            "top_wallet": top_wallet, "top_wallet_cohort_claims": top_n,
            "top_wallet_share_of_cohort_pct": pct(top_n, sum(wal.values())),
            "cohort_pct": pct(sum(c["cohort"] for c in cs), len(cs)),
            "cohort_pct_excluding_top_wallet": pct(sum(c["cohort"] for c in rest), len(rest)),
        }

    # Cohort share on keyword bounties versus ordinary bounties
    brief_mix = {}
    for label, cs in [("nov_1_18", nov), ("dec_1_18", dec)]:
        brief_mix[label] = {}
        for kind, sub in [("keyword_bounty", [c for c in cs if bmap[(c["chainId"], c["bountyId"])]["kw"]]),
                          ("ordinary_bounty", [c for c in cs if not bmap[(c["chainId"], c["bountyId"])]["kw"]])]:
            brief_mix[label][kind] = {
                "claims": len(sub), "cohort_claims": sum(c["cohort"] for c in sub),
                "cohort_pct": pct(sum(c["cohort"] for c in sub), len(sub)),
                "keyword_claim_pct": pct(sum(c["kw"] for c in sub), len(sub)),
            }

    # Money: targeted and accepted bounty value, issuance and funding
    money = {}
    for label, cs, month in [("nov_1_18", nov, 11), ("dec_1_18", dec, 12)]:
        entry = {}
        for kind, sub in [("cohort", [c for c in cs if c["cohort"]]), ("other", [c for c in cs if not c["cohort"]])]:
            amts = [int(bmap[(c["chainId"], c["bountyId"])]["amount"]) / 1e18 for c in sub]
            acc = [c for c in sub if c["isAccepted"]]
            entry[kind] = {
                "claims": len(sub),
                "median_bounty_eth": round(statistics.median(amts), 5) if amts else 0,
                "accepted": len(acc), "accepted_pct": pct(len(acc), len(sub)),
                "accepted_bounty_eth": round(sum(int(bmap[(c["chainId"], c["bountyId"])]["amount"]) / 1e18 for c in acc), 4),
            }
        bs = [b for b in bounties if b["dt"].year == 2026 and b["dt"].month == month and b["dt"].day <= 18]
        entry["bounties"] = {
            "posted": len(bs), "keyword": sum(b["kw"] for b in bs),
            "disclosed_agent": sum(b["disc"] for b in bs),
            "by_cohort_wallets": sum(b["issuer"].lower() in first_disc for b in bs),
            "eth": round(sum(int(b["amount"]) for b in bs) / 1e18, 4),
            "keyword_eth": round(sum(int(b["amount"]) for b in bs if b["kw"]) / 1e18, 4),
        }
        entry["claims_on_kenny_bounties"] = sum(bmap[(c["chainId"], c["bountyId"])]["issuer"].lower() == KENNY for c in cs)
        entry["cohort_claims_on_kenny_bounties"] = sum(
            c["cohort"] and bmap[(c["chainId"], c["bountyId"])]["issuer"].lower() == KENNY for c in cs)
        money[label] = entry

    cohort_parts = [p for p in parts if p["userAddress"].lower() in first_disc]
    funding = {
        "cohort_wallet_participations_all_time": len(cohort_parts),
        "cohort_wallet_participation_eth": round(sum(int(p["amount"]) for p in cohort_parts) / 1e18, 6),
        "own_bounty_participations": sum(
            1 for p in cohort_parts
            if (p["chainId"], p["bountyId"]) in bmap
            and bmap[(p["chainId"], p["bountyId"])]["issuer"].lower() == p["userAddress"].lower()),
    }

    metrics = {
        "snapshot_note": "Indexer pull on 19 Dec 2026. December headline window is 1 to 18 Dec UTC. Bounty 1619 claims excluded.",
        "totals": {
            "bounties_indexed": len(bounties), "claims_indexed": len(claims),
            "claims_in_population": len(population),
            "claims_with_timestamp": sum(bool(c["ts"]) for c in population),
            "transactions_indexed": len(txs), "participations_indexed": len(parts),
            "disclosed_claims_all_time": sum(c["disc"] for c in population),
            "disclosed_wallets_all_time": len(first_disc),
        },
        "monthly_2026": monthly,
        "matched_windows": matched,
        "turnover_by_first_disclosure_month": turnover,
        "disclosed_by_31_oct": {
            "wallets": len(disclosed_by_oct),
            "active_cohort_dec_1_18": len({c["issuer"].lower() for c in dec if c["cohort"] and c["issuer"].lower() in disclosed_by_oct}),
        },
        "disclosed_wallet_claim_span_days": {
            "median": round(statistics.median(spans), 1),
            "wallets": len(spans),
            "span_7_days_or_less": sum(s <= 7 for s in spans),
            "span_30_days_or_less": sum(s <= 30 for s in spans),
            "note": "Right censored for recent wallets, so read with the by October survival count.",
        },
        "concentration": concentration,
        "brief_mix": brief_mix,
        "money": money,
        "funding": funding,
        "chains_dec_1_18": {
            "claims": dict(collections.Counter(str(c["chainId"]) for c in dec)),
            "cohort_claims": dict(collections.Counter(str(c["chainId"]) for c in dec if c["cohort"])),
        },
    }

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    with open(os.path.join(args.out_dir, "data.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["claim_id", "chain_id", "date_utc", "bounty_id", "wallet",
                    "keyword", "disclosed_agent", "cohort", "hybrid_human_ai",
                    "accepted", "bounty_keyword", "bounty_eth", "title"])
        for c in sorted([c for c in population if c["dt"] and c["dt"].year == 2026], key=lambda x: x["ts"]):
            b = bmap.get((c["chainId"], c["bountyId"]), {})
            w.writerow([c["id"], c["chainId"], c["dt"].strftime("%Y-%m-%d"), c["bountyId"],
                        c["issuer"], int(c["kw"]), int(c["disc"]), int(c["cohort"]),
                        int(c["hybrid"]), int(bool(c["isAccepted"])), int(bool(b.get("kw"))),
                        round(int(b.get("amount", 0)) / 1e18, 6), c["title"][:160]])
    print(json.dumps(metrics["matched_windows"], indent=2))
    print("wrote metrics.json and data.csv to", args.out_dir)


if __name__ == "__main__":
    main()
