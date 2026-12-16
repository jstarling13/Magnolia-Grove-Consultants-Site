"""Stress-tests the alternative swaps for package A (freight and tax inside the $8,000).

Freight is modeled as a share of merchandise (the tracker's estimate for package A: $545.37 on $6,715 = 8.12%)
and stressed at 1.0x / 1.25x / 1.5x. Sales tax 8% on merchandise + freight (Harris County, freight taxable).
A package is only accepted if it fits $8,000 all-in at the 1.25x freight stress.
"""
import itertools, json
from price_cost import DATA

r2 = lambda v: round(v + 1e-9, 2)
FREIGHT_SHARE, TAX, BUDGET, PROOFS = 545.37 / 6715.0, 0.08, 8000.0, 32.50
ALT = {  # tiers (qty, price, cost), setup (price, cost) — from strategy/alternatives.json (ESP+)
    "Tote: Premium Imprint 24oz Large": dict(tiers=[(25,18.58,11.148),(50,16.5,9.9),(100,15.5,9.3)], setup=(50,35), run=(0,0)),
    "Slim: WBPromotion full color": dict(tiers=[(100,1.6,0.8),(200,1.48,0.74),(300,1.44,0.72),(500,1.34,0.67),(1000,1.22,0.61)], setup=(0,0), run=(0,0)),
    "Umbrella: Brand It two-tone": dict(tiers=[(50,13.15,7.89),(100,12.587,7.552),(200,12.45,7.47)], setup=(80,48), run=(0,0)),
    "Umbrella: I Promotion Pro Rebel": dict(tiers=[(25,20.75,12.45),(100,19.9,11.94),(250,19.55,11.73)], setup=(60,60), run=(0,0)),
}
SRC = {**DATA, **ALT}

def line(n, q):
    d = SRC[n]; tier = [t for t in d["tiers"] if t[0] <= q][-1]
    run = d["run"]; rp, rc = (run[max(k for k in run if k <= q)] if isinstance(run, dict) else run)
    return q * (r2(tier[1]) + rp) + d["setup"][0], q * (tier[2] + rc) + d["setup"][1]

def evaluate(pk):
    P = C = 0
    for n, q in pk.items():
        p, c = line(n, q); P += p; C += c
    P += PROOFS; C += 10 + 12.50 * 0.8   # coozie proof costs us $10; Leatherman proof assumed 80% (unknown)
    allin = {s: (P + FREIGHT_SHARE * P * s) * (1 + TAX) for s in (1.0, 1.25, 1.5)}
    return dict(merch=round(P, 2), profit=round(P - C, 2), pieces=sum(pk.values()), allin={k: round(v, 2) for k, v in allin.items()})

BASE = {"Leatherman® Rev": 24, "Stainless Steel Cup": 100, "The Rebel Umbrella": 50, "Collapsible Can Cooler": 1000,
        "Slim Can Cooler": 300, "Mobile Office Pencil Case": 65, "Tres-Chic Metal Stylus Pen": 500,
        "3-LED Mini Flashlight": 100, "The Madelyn Cotton Canvas Tote Bag": 20}

def variants():
    for tote, slim, umb in itertools.product((None, "Tote: Premium Imprint 24oz Large"), (None, "Slim: WBPromotion full color"),
                                             (None, "Umbrella: Brand It two-tone", "Umbrella: I Promotion Pro Rebel")):
        pk = dict(BASE)
        if tote: pk.pop("The Madelyn Cotton Canvas Tote Bag"); pk[tote] = 25
        if slim: pk.pop("Slim Can Cooler"); pk[slim] = 300
        if umb: pk.pop("The Rebel Umbrella"); pk[umb] = 50
        yield (tote, slim, umb), pk

# reinvestment choices (client favourites first), each a list of allowed quantities
def refill_options(pk):
    opts = {"Stainless Steel Cup": [100, 150, 250], "Mobile Office Pencil Case": [65, 75, 100],
            "Collapsible Can Cooler": [1000, 1250, 1500], "3-LED Mini Flashlight": [100, 200, 400],
            "Tres-Chic Metal Stylus Pen": [500, 750, 1000]}
    tote = next(k for k in pk if "Tote" in k)
    opts[tote] = [pk[tote], 50] if "Premium" in tote else [20, 50]
    umb = next(k for k in pk if "Umbrella" in k)
    opts[umb] = [50, 75, 100]
    return opts

results = []
for key, pk0 in variants():
    opts = refill_options(pk0)
    best = None
    for combo in itertools.product(*opts.values()):
        pk = dict(pk0); pk.update(zip(opts.keys(), combo))
        ev = evaluate(pk)
        if ev["allin"][1.25] <= BUDGET and (best is None or ev["profit"] > best[0]["profit"]):
            best = (ev, pk)
    base_ev = evaluate(pk0)
    results.append(dict(swaps=[k for k in key if k] or ["none (package A)"], as_is=base_ev,
                        best_refill=best[0] if best else None, best_package=best[1] if best else None))

for r in sorted(results, key=lambda r: -(r["best_refill"] or {"profit": 0})["profit"]):
    a, b = r["as_is"], r["best_refill"]
    print(f"{' + '.join(s.split(':')[0] + (':' + s.split(':')[1] if ':' in s else '') for s in r['swaps'])[:72]:72}")
    print(f"    as swapped : merch ${a['merch']:,.2f} profit ${a['profit']:,.2f} pcs {a['pieces']:,} all-in @1x ${a['allin'][1.0]:,.0f} @1.25x ${a['allin'][1.25]:,.0f} @1.5x ${a['allin'][1.5]:,.0f}")
    if b:
        print(f"    + refill   : merch ${b['merch']:,.2f} profit ${b['profit']:,.2f} pcs {b['pieces']:,} all-in @1x ${b['allin'][1.0]:,.0f} @1.25x ${b['allin'][1.25]:,.0f} @1.5x ${b['allin'][1.5]:,.0f}")
        print("      changes:", {k: v for k, v in r["best_package"].items() if BASE.get(k) != v})
json.dump(results, open("strategy/stress_results.json", "w"), indent=1, ensure_ascii=False)
