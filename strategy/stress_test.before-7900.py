"""Budget stress test for the Georgia Power order: everything (merchandise incl. required proofs + freight + sales tax)
must stay UNDER $8,000. Run from the project folder:  PYTHONPATH=. python3 strategy/stress_test.py

Freight: per-item estimates from strategy/freight_estimates*.json (freight_estimates.py; missing files are fine) at four
levels: Cheapest option (DEFAULT plan: $0 where the price includes shipping or the supplier's standard US shipping is free,
otherwise the study's Expected = FedEx Ground list + fuel), Low (upside), Expected, High (risk). Items without a study
estimate fall back to 8.12% of their merchandise (the tracker's old package-A ratio) x the level factor.
Sales tax 9% on merchandise + freight (ship-to ZIP 31904 = Columbus / Muscogee County, GA DOR code 106, Oct 1 2026 chart).

Reports:
  1. RECOMMENDED (Peerless Rebel), Recommended + Brand It umbrella, and package A at every freight level.
  2. Original swap/refill search (tiers only), now accepting a package only if it is under $8,000 at HIGH freight;
     best = max profit.
  3. Closest-to-cap search (user objective, Oct 14): all-in at CHEAPEST-option freight as close to $8,000 as possible while
     strictly under it. Same must-haves and swaps; fill items (coozies, pens, flashlights, cups) may take ANY quantity
     within their old refill range. Ranking: packages with a gap under $50 first, max profit among them (smaller gap breaks
     ties); if none get under $50, the smallest gap. Reported separately for the Peerless Rebel and the Brand It umbrella.
     The I Promotion Pro Rebel Inverted is excluded everywhere (1-color only; the client needs a full-color logo).
"""
import itertools
import json
from pathlib import Path

import freight_estimates as fe
from price_cost import DATA

r2 = fe.r2
BUDGET, TAX, GAP_TARGET = 8000.0, 0.09, 50.0
FREIGHT_SHARE = 545.37 / 6715.0          # fallback: freight as a share of merchandise (no study estimate)
LEVELS, LABEL = fe.LEVELS, fe.LEVEL_LABEL
PROOF = {"Collapsible Can Cooler": (20.00, 10.00), "Leatherman® Rev": (12.50, 10.00)}  # required proof (client, our cost)
ONE_COLOR_ONLY = {"The Rebel Inverted Umbrella"}  # ESP+ Full Color Process = No: excluded (full-color logo required)
OUT = Path(__file__).resolve().parent / "stress_results.json"

EST, LOG = fe.load(list(DATA), verbose=False)

PEERLESS, BRANDIT = "The Rebel Umbrella", "Two-Tone Inversion Umbrella"
MADELYN, LARGE_TOTE = "The Madelyn Cotton Canvas Tote Bag", "Large Canvas Boat Tote"
FS_SLIM, FC_SLIM = "Slim Can Cooler", "Full-Color Slim Can Cooler"

RECOMMENDED = {"Leatherman® Rev": 24, "Stainless Steel Cup": 125, BRANDIT: 50, "Collapsible Can Cooler": 1488,
               FC_SLIM: 500, "Mobile Office Pencil Case": 75, "Tres-Chic Metal Stylus Pen": 500,
               "3-LED Mini Flashlight": 100, LARGE_TOTE: 25}   # FINAL package (client PDF), Oct 14
RECOMMENDED_BRANDIT = {**{k: v for k, v in RECOMMENDED.items() if k != PEERLESS}, BRANDIT: 50}
BASE = {"Leatherman® Rev": 24, "Stainless Steel Cup": 100, PEERLESS: 50, "Collapsible Can Cooler": 1000,
        FS_SLIM: 300, "Mobile Office Pencil Case": 65, "Tres-Chic Metal Stylus Pen": 500,
        "3-LED Mini Flashlight": 100, MADELYN: 20}   # package A (client PDF)


def line(n, q):
    """(client total, our cost) incl. setup, run charge and required proof; same rules as the tracker."""
    d = DATA[n]
    tier = [t for t in d["tiers"] if t[0] <= q][-1]
    run = d["run"]
    rp, rc = (run[max(k for k in run if k <= q)] if isinstance(run, dict) else run)
    pc, pk = PROOF.get(n, (0, 0))
    return q * (r2(tier[1]) + rp) + d["setup"][0] + pc, q * (tier[2] + rc) + d["setup"][1] + pk


def freight(n, q, lv):
    return fe.item_freight(n, q, lv, EST, line(n, q)[0] * FREIGHT_SHARE)


def allin(merch, f):
    return merch + f + r2(TAX * (merch + f))


def evaluate(pk):
    pk = {n: q for n, q in pk.items() if q}
    if ONE_COLOR_ONLY & set(pk):
        print(f"    note: {sorted(ONE_COLOR_ONLY & set(pk))} is 1-color only (excluded from full-color packages)")
    P = sum(line(n, q)[0] for n, q in pk.items())
    C = sum(line(n, q)[1] for n, q in pk.items())
    F = {lv: round(sum(freight(n, q, lv) for n, q in pk.items()), 2) for lv in LEVELS}
    A = {lv: round(allin(P, F[lv]), 2) for lv in LEVELS}
    return dict(merch=round(P, 2), cost=round(C, 2), profit=round(P - C, 2), ours_60=round((P - C) * 0.6, 2),
                pieces=sum(pk.values()), freight=F, allin=A, gap_cheapest=round(BUDGET - A["cheapest"], 2),
                under={lv: A[lv] < BUDGET for lv in LEVELS},
                freight_basis={n: ("included" if n in fe.INCLUDED else "free std (cheapest)" if n in fe.FREE_STANDARD
                                   else "study" if n in EST else "8.12% fallback") for n in pk})


def show(title, ev, pk=None):
    print(f"{title}")
    print(f"    merch ${ev['merch']:,.2f}  profit ${ev['profit']:,.2f}  our 60% ${ev['ours_60']:,.2f}  pcs {ev['pieces']:,}")
    print("    freight " + "  ".join(f"{LABEL[lv]} ${ev['freight'][lv]:,.2f}" for lv in LEVELS))
    print("    all-in  " + "  ".join(f"{LABEL[lv]} ${ev['allin'][lv]:,.2f} {'UNDER' if ev['under'][lv] else 'OVER'}"
                                     for lv in LEVELS))
    if pk:
        print("    package", json.dumps(pk, ensure_ascii=False))


# ---------------------------------------------------------------------------------------------------------------
# 1. Named packages
# ---------------------------------------------------------------------------------------------------------------
NAMED = {"RECOMMENDED (Peerless Rebel)": RECOMMENDED, "Recommended + Brand It umbrella": RECOMMENDED_BRANDIT,
         "Package A (client PDF)": BASE}
print("Freight study:", ", ".join(sorted({r["file"] for r in EST.values()})) or "none (8.12% fallback for every item)")
for ln in LOG:
    if "replaced" in ln or "kept" in ln or "ignored" in ln or "could not" in ln:
        print("   ", ln)
print(f"Sales tax {TAX:.0%} (ZIP 31904, Muscogee County). Hard cap: all-in UNDER ${BUDGET:,.0f}.\n")
named = {}
for title, pk in NAMED.items():
    named[title] = dict(package=pk, **evaluate(pk))
    show(title, named[title])
print()


# ---------------------------------------------------------------------------------------------------------------
# 2. Original swap / refill search (price-break quantities), accepted only if under $8,000 at HIGH freight
# ---------------------------------------------------------------------------------------------------------------
def variants():
    for tote, slim, umb in itertools.product((None, LARGE_TOTE), (None, FC_SLIM), (None, BRANDIT)):
        pk = dict(BASE)
        if tote: pk.pop(MADELYN); pk[tote] = 25
        if slim: pk.pop(FS_SLIM); pk[slim] = 300
        if umb: pk.pop(PEERLESS); pk[umb] = 50
        yield (tote, slim, umb), pk


def refill_options(pk):
    opts = {"Stainless Steel Cup": [100, 150, 250], "Mobile Office Pencil Case": [65, 75, 100],
            "Collapsible Can Cooler": [1000, 1250, 1500], "3-LED Mini Flashlight": [100, 200, 400],
            "Tres-Chic Metal Stylus Pen": [500, 750, 1000]}
    tote = next(k for k in pk if "Tote" in k)
    opts[tote] = [pk[tote], 50] if tote == LARGE_TOTE else [20, 50]
    umb = next(k for k in pk if "Umbrella" in k)
    opts[umb] = [50, 75, 100]
    return opts


results = []
for key, pk0 in variants():
    opts = refill_options(pk0)
    best = None
    for combo in itertools.product(*opts.values()):
        pk = dict(pk0)
        pk.update(zip(opts.keys(), combo))
        ev = evaluate(pk)
        if ev["allin"]["high"] < BUDGET and (best is None or ev["profit"] > best[0]["profit"]):
            best = (ev, pk)
    results.append(dict(swaps=[k for k in key if k] or ["none (package A)"], as_is=evaluate(pk0),
                        best_refill=best[0] if best else None, best_package=best[1] if best else None))
results.sort(key=lambda r: -(r["best_refill"] or {"profit": 0})["profit"])
top_high = results[0] if results[0]["best_refill"] else None
print("=== Max-profit package under $8,000 at HIGH freight (tier quantities; swap/refill search) ===")
for r in results[:4]:
    if r["best_refill"]:
        show("  swaps: " + " + ".join(r["swaps"]), r["best_refill"],
             {k: v for k, v in r["best_package"].items() if BASE.get(k) != v})
print()

# ---------------------------------------------------------------------------------------------------------------
# 3. Closest to $8,000 at CHEAPEST-option freight (fill items at any quantity in range)
# ---------------------------------------------------------------------------------------------------------------
FILL_RANGE = {"Stainless Steel Cup": (100, 250), "Collapsible Can Cooler": (1000, 1500), "slim": (300, 500),
              "Tres-Chic Metal Stylus Pen": (500, 1000), "3-LED Mini Flashlight": (100, 400)}
FILL_GRID = {"Stainless Steel Cup": [100, 150, 250], "Collapsible Can Cooler": [1000, 1250, 1500], "slim": [300, 500],
             "Tres-Chic Metal Stylus Pen": [500, 750, 1000], "3-LED Mini Flashlight": [100, 200, 400]}
_cache = {}


def item(n, q):
    """(merch, cost, {level: freight}) for one item, cached."""
    k = (n, q)
    if k not in _cache:
        m, c = line(n, q)
        _cache[k] = (m, c, {lv: freight(n, q, lv) for lv in LEVELS})
    return _cache[k]


def near_cap_search(umbrella):
    best = None
    for tote, tq in ((MADELYN, 20), (MADELYN, 50), (LARGE_TOTE, 25), (LARGE_TOTE, 50)):
        for uq, pq, slim in itertools.product((50, 75, 100), (65, 75, 100), (FS_SLIM, FC_SLIM)):
            fixed = {"Leatherman® Rev": 24, umbrella: uq, "Mobile Office Pencil Case": pq, tote: tq}
            fills = {("slim" if k == "slim" else k): (slim if k == "slim" else k) for k in FILL_GRID}
            for last in FILL_GRID:
                others = [k for k in FILL_GRID if k != last]
                for combo in itertools.product(*(FILL_GRID[k] for k in others)):
                    pk = dict(fixed)
                    pk.update({fills[k]: q for k, q in zip(others, combo)})
                    m = c = 0.0
                    f = 0.0
                    for n, q in pk.items():
                        im, ic, iff = item(n, q)
                        m, c, f = m + im, c + ic, f + iff["cheapest"]
                    ln = fills[last]
                    lo, hi = FILL_RANGE[last]

                    def total(q):
                        im, ic, iff = item(ln, q)
                        return allin(m + im, round(f + iff["cheapest"], 2))
                    if total(lo) >= BUDGET:
                        continue
                    # largest q in range that stays under the cap (binary search, then a local scan for tier drops)
                    a, z = lo, hi
                    while a < z:
                        mid = (a + z + 1) // 2
                        if total(mid) < BUDGET:
                            a = mid
                        else:
                            z = mid - 1
                    qb = max((q for q in range(a, min(hi, a + 40) + 1) if total(q) < BUDGET), default=a)
                    pk[ln] = qb
                    gap = BUDGET - total(qb)
                    profit = m + item(ln, qb)[0] - c - item(ln, qb)[1]
                    keyv = (gap < GAP_TARGET, profit if gap < GAP_TARGET else -gap, -gap)
                    if best is None or keyv > best[0]:
                        best = (keyv, dict(pk))
    pk = best[1]
    order = list(RECOMMENDED) + [n for n in pk if n not in RECOMMENDED]
    pk = {n: pk[n] for n in sorted(pk, key=lambda n: order.index(n) if n in order else 99)}
    return dict(package=pk, **evaluate(pk))


print("=== Closest to $8,000 (strictly under) at CHEAPEST-option freight; profit breaks ties among gaps < $50 ===")
best_near = {}
for label, umb in (("Peerless Rebel", PEERLESS), ("Brand It umbrella", BRANDIT)):
    best_near[label] = near_cap_search(umb)
    ev = best_near[label]
    show(f"  Best with {label}: gap to $8,000 at Cheapest = ${ev['gap_cheapest']:,.2f}", ev, ev["package"])

json.dump(dict(assumptions=dict(tax=TAX, ship_to_zip="31904", budget=BUDGET, gap_target=GAP_TARGET, levels=LABEL,
                                fallback_freight_share=FREIGHT_SHARE, fallback_factors=fe.FALLBACK_FACTOR,
                                freight_files=sorted({r["file"] for r in EST.values()}),
                                excluded_one_color=sorted(ONE_COLOR_ONLY), proofs=PROOF),
               packages=named, max_profit_under_cap_at_high=top_high, best_near_cap=best_near, variants=results),
          open(OUT, "w"), indent=1, ensure_ascii=False)
print(f"\nwrote {OUT.relative_to(Path.cwd()) if OUT.is_relative_to(Path.cwd()) else OUT}")
