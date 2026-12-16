#!/usr/bin/env python3
"""Deal optimizer for the Georgia Power order.

Run from the project folder:  python3 strategy/optimize.py
Reads price_cost.DATA (catalog price + our net cost per tier) and build_pricing (display names, PACKAGE).
Writes strategy/optimize_results.json (raw search output used by plan.md / packages.json).

Money model (matches build_pricing / the tracker):
  client unit = round(catalog price, 2) + run price;  client line = q * unit + setup price
  our cost    = q * (tier cost + run cost) + setup cost
  profit      = client line - our cost   (no markup above catalog; freight & tax are pass-through, no margin)
Known ESP+ fees that are not in the PDF (proofs, handling, PMS) are added to both client total and our cost
as a separate "fees" amount so the budget check is honest.
"""
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from price_cost import DATA  # noqa: E402
import build_pricing as b  # noqa: E402

BUDGET = 8000.0
OUR_SHARE = 0.60
# Grand total = merch + fees + freight + tax, tax = 8% on all of it (Harris County, GA 31811: 4% state + 4% local,
# GA DOR chart Oct-Dec 2026; freight billed by the seller is taxable in GA; Georgia Power not tax-exempt).
# Freight per product = build_tracker.freight_est (carton/zone model from ESP+ ship data; ~$545 = 7.8% for the
# current package). "est" = that estimate; "est+25%" = cushion for the coozie's overseas quote-on-request shipping.
TAX = 0.08
SCENARIOS = {
    "merch_only": dict(freight=0.0, tax=0.0, label="Freight & tax billed on top of the $8,000"),
    "all_in": dict(freight=1.0, tax=TAX, label="Estimated freight + 8% tax inside the $8,000"),
    "all_in_cushion": dict(freight=1.25, tax=TAX, label="Freight estimate +25% + 8% tax inside the $8,000"),
}
SENS = {}

# ESP+ charges the audit found that are required/likely but not in the PDF: (client $, our cost $)
FEES = {
    "Collapsible Can Cooler": (20.0, 10.0),        # virtual proof (WBPromotion, 2x)
    "Leatherman® Rev": (12.5, 10.0),               # paper proof
    "The Rebel Umbrella": (3.0, 2.7),              # handling
    "Boxed Cleaner Kit": (23.0, 18.4),             # paper proof (coded per-piece in ESP+, surely per order)
    "Deluxe First Aid Event Kit": (62.5, 50.5),    # virtual proof 10 + PMS 50 + 1 packaging box 2.50
    "16 ft Locking Tape Measure": (50.0, 40.0),    # PMS match
}


def _load_freight():
    """Import build_tracker.freight_est without openpyxl installed (stub the spreadsheet modules)."""
    import types
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        class _D:
            def __init__(self, *a, **k): pass
            def __call__(self, *a, **k): return _D()
            def __getattr__(self, k): return _D()
        for mod in ("openpyxl", "openpyxl.formatting", "openpyxl.formatting.rule", "openpyxl.styles", "openpyxl.utils",
                    "openpyxl.worksheet", "openpyxl.worksheet.datavalidation"):
            m = types.ModuleType(mod)
            m.__getattr__ = lambda k: _D
            sys.modules[mod] = m
    import build_tracker
    return build_tracker.freight_est


freight_est = _load_freight()


def unit(v):
    return round(v + 1e-9, 2)


def run_at(run, q):
    if isinstance(run, dict):
        lo = max(k for k in run if k <= q)
        return run[lo]
    return run


def tier(name, q):
    t = [x for x in DATA[name]["tiers"] if x[0] <= q]
    if not t:
        raise ValueError(f"{name}: {q} below minimum")
    return t[-1]


def line(name, q):
    d = DATA[name]
    _, price, cost = tier(name, q)
    rp, rc = run_at(d["run"], q)
    sp, sc = d["setup"]
    fp, fc = FEES.get(name, (0.0, 0.0))
    client = q * (unit(price) + rp) + sp
    ours = q * (cost + rc) + sc
    return dict(q=q, unit=unit(price) + rp, client=round(client, 2), cost=round(ours, 4),
                profit=round(client - ours, 4), fee_client=fp, fee_cost=fc)


# --- client value: "retail value" = q x price at the item's smallest-order tier, weighted by client preference
PREF = {
    "Leatherman® Rev": 1.0, "Stainless Steel Cup": 1.0, "Collapsible Can Cooler": 1.0, "Slim Can Cooler": 1.0,
    "3-LED Mini Flashlight": 1.0,
    "Mobile Office Pencil Case": 1.1, "Tres-Chic Metal Stylus Pen": 1.1, "The Madelyn Cotton Canvas Tote Bag": 1.1,
    "The Rebel Umbrella": 1.2,
}
NEW_WEIGHT = 0.9  # items the client did not ask for


def value(name, q):
    d = DATA[name]
    first_price = d["tiers"][0][1]
    rp, _ = run_at(d["run"], d["tiers"][0][0])
    return q * (unit(first_price) + rp) * PREF.get(name, NEW_WEIGHT)


# --- search space -------------------------------------------------------------------------------------------
# Two option sets for the must-haves.
#  "client" = never below what the client has already seen for the items they love / asked for (safe to present)
#  "open"   = any sensible quantity at or above the supplier minimum (shows where pure profit-seeking would go)
MUST_SETS = {
    "client": {
        "Leatherman® Rev": [24, 48],
        "Stainless Steel Cup": [75, 100, 150, 200, 250, 300, 500],
        "The Rebel Umbrella": [50, 75, 100],
        "Collapsible Can Cooler": [750, 1000, 1250, 1500],
        "Slim Can Cooler": [300, 400, 500],
        "Mobile Office Pencil Case": [65, 75, 100, 125, 150],
        "Tres-Chic Metal Stylus Pen": [500, 750, 1000],
        "3-LED Mini Flashlight": [100, 200],
        "The Madelyn Cotton Canvas Tote Bag": [20, 30, 50],
    },
    "open": {
        "Leatherman® Rev": [24, 48],
        "Stainless Steel Cup": [100, 150, 250, 500],
        "The Rebel Umbrella": [25, 50, 100],
        "Collapsible Can Cooler": [500, 750, 1000, 1250, 1500],
        "Slim Can Cooler": [300, 500],
        "Mobile Office Pencil Case": [65, 75, 100, 150],
        "Tres-Chic Metal Stylus Pen": [250, 500, 1000],
        "3-LED Mini Flashlight": [100, 200],
        "The Madelyn Cotton Canvas Tote Bag": [10, 20, 50],
    },
}
MUST = MUST_SETS["open"]
OPTIONAL = {  # not requested; at most MAX_NEW of these
    "Deluxe First Aid Event Kit": [100, 250],
    "Boxed Cleaner Kit": [100, 250],
    "Sound Zone Wireless Earbuds": [10, 20],
    "Women's Ponytail Cap": [100],
    "Men's Relaxed Golf Cap": [48, 72, 144],
    '3" × 5" Waterproof Notebook': [300, 500],
    "16 ft Locking Tape Measure": [250],
    "Basic Manicure Set": [250],
    "2L Waterproof Dry Bag": [100],
    "Premium Caddy Golf Towel": [50],
    "Platinum Golf Kit": [25],
    "15 Oz. BruMate Muv Fashion Colors": [24, 48],
    "Magnetic Wireless Power Bank": [100],
}
MAX_NEW = 2
LINE_CAP = 0.25  # no single line over 25% of merchandise spend

names = [p["name"] for p in b.PRODUCTS]
for n in list(MUST) + list(OPTIONAL):
    assert n in names and n in DATA, n


def agg(items):
    """items: list of (name, q) -> (merch, cost, fees_c, fees_k, value, maxline)"""
    m = c = fc = fk = v = ml = fr = 0.0
    for n, q in items:
        L = line(n, q)
        m += L["client"]; c += L["cost"]; fc += L["fee_client"]; fk += L["fee_cost"]
        v += value(n, q); ml = max(ml, L["client"]); fr += freight_est(n, q)
    return m, c, fc, fk, v, ml, fr


def grand(merch, fees, freight, sc):
    return (merch + fees + sc["freight"] * freight) * (1 + sc["tax"])


def evaluate(pkg, sc=None):
    rows = []
    for n, q in pkg.items():
        L = line(n, q)
        rows.append(dict(product=n, qty=q, unit=L["unit"], client=L["client"], cost=round(L["cost"], 2),
                         profit=round(L["profit"], 2),
                         margin=round(L["profit"] / L["client"], 4),
                         share_of_spend=None))
    merch = sum(r["client"] for r in rows)
    for r in rows:
        r["share_of_spend"] = round(r["client"] / merch, 4)
    m, c, fc, fk, v, ml, fr = agg(list(pkg.items()))
    out = dict(rows=rows, merch=round(m, 2), cost=round(c, 2), profit_merch=round(m - c, 2),
               fees_client=round(fc, 2), fees_cost=round(fk, 2),
               profit=round(m + fc - c - fk, 2), margin=round((m + fc - c - fk) / (m + fc), 4),
               our_share=round(OUR_SHARE * (m + fc - c - fk), 2), value=round(v, 2),
               pieces=sum(pkg.values()), types=len(pkg), freight_est=round(fr, 2),
               tax_all_in=round(TAX * (m + fc + fr), 2))
    out["grand"] = {k: round(grand(m, fc, fr, s), 2) for k, s in {**SCENARIOS, **SENS}.items()}
    out["leftover"] = {k: round(BUDGET - g, 2) for k, g in out["grand"].items()}
    return out


def search(must_set="open", max_new=MAX_NEW, lambdas=(0.0, 0.02, 0.05, 0.1, 0.2, 0.5, 1e6)):
    """Exhaustive search: every must-have quantity combo x every set of <= max_new new product types.
    For each scenario and each lambda, keeps the package maximising profit + lambda * client value
    (lambda = 1e6 means: maximise client value, profit as tie-break)."""
    MUSTX = MUST_SETS[must_set]
    keys = list(MUSTX)
    must = [(agg(list(zip(keys, qs))), qs) for qs in itertools.product(*(MUSTX[k] for k in keys))]
    opt_items = [(n, q) for n, qs in OPTIONAL.items() for q in qs]
    opts = [()]
    for r in range(1, max_new + 1):
        for combo in itertools.combinations(opt_items, r):
            if len({n for n, _ in combo}) == r:
                opts.append(combo)
    best = {s_: {lam: (-1e18, None) for lam in lambdas} for s_ in SCENARIOS}
    facs = {s_: (sc["freight"], 1 + sc["tax"]) for s_, sc in SCENARIOS.items()}
    n_eval = 0
    for oc in opts:
        om, oc_, ofc, ofk, ov, oml, ofr = agg(list(oc)) if oc else (0, 0, 0, 0, 0, 0, 0)
        for (mm, mc, mfc, mfk, mv, mml, mfr), qs in must:
            T = mm + om
            F = mfc + ofc
            if T + F > BUDGET or max(mml, oml) > LINE_CAP * T:
                continue
            n_eval += 1
            prof = T + F - mc - oc_ - mfk - ofk
            val = mv + ov
            FR = mfr + ofr
            for s_, (ff, tf) in facs.items():
                if (T + F + ff * FR) * tf > BUDGET:
                    continue
                bs = best[s_]
                for lam in lambdas:
                    o = prof + lam * val if lam < 1e5 else val + 1e-6 * prof
                    if o > bs[lam][0]:
                        bs[lam] = (o, (qs, oc))
    res = {}
    for s_ in SCENARIOS:
        res[s_] = {}
        for lam, (o, sol) in best[s_].items():
            if sol is None:
                continue
            qs, oc = sol
            pkg = dict(zip(keys, qs))
            pkg.update(dict(oc))
            res[s_][str(lam)] = dict(package=pkg, **{k: v for k, v in evaluate(pkg).items() if k != "rows"})
    return res, n_eval


def upgrade_steps(pkg):
    """Marginal economics of moving each line one step up (next price break / sensible step)."""
    steps = {
        "Collapsible Can Cooler": 250, "Slim Can Cooler": 200, "Stainless Steel Cup": 100, "Tres-Chic Metal Stylus Pen": 500,
        "3-LED Mini Flashlight": 100, "Mobile Office Pencil Case": 25, "The Madelyn Cotton Canvas Tote Bag": 30,
        "The Rebel Umbrella": 50, "Leatherman® Rev": 24,
    }
    out = []
    for n, q in pkg.items():
        if n not in steps:
            continue
        q2 = q + steps[n]
        a, c = line(n, q), line(n, q2)
        dc = c["client"] - a["client"]
        dp = c["profit"] - a["profit"]
        out.append(dict(product=n, from_qty=q, to_qty=q2, add_client=round(dc, 2), add_profit=round(dp, 2),
                        profit_per_dollar=round(dp / dc, 3), unit_before=a["unit"], unit_after=c["unit"]))
    return sorted(out, key=lambda r: -r["profit_per_dollar"])


if __name__ == "__main__":
    import time
    t = time.time()
    out = dict(current=evaluate(dict(b.PACKAGE)), search={}, upgrades=upgrade_steps(dict(b.PACKAGE)))
    for ms in ("client", "open"):
        for mn in (0, 1, 2):
            res, n = search(ms, mn)
            out["search"][f"{ms}/new{mn}"] = res
            print(f"### must={ms} max_new={mn}  ({n:,} feasible combos)")
            for s_, d in res.items():
                print("  ==", s_)
                seen = set()
                for lam, r in d.items():
                    key = json.dumps(r["package"], sort_keys=True)
                    tag = "" if key not in seen else " (same)"
                    seen.add(key)
                    print(f"    lam={lam:>9} merch={r['merch']:8.2f} profit={r['profit']:8.2f} m={r['margin']:.3f} "
                          f"val={r['value']:7.0f} pcs={r['pieces']:5d} left={r['leftover'][s_]:7.2f}{tag} "
                          + ("" if tag else str({k[:14]: v for k, v in r['package'].items()})))
    (HERE / "optimize_results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"done in {time.time() - t:.0f}s")
    print("UPGRADES from current package:")
    for u in out["upgrades"]:
        print("  ", u)


# ---------------------------------------------------------------------------------------------------------------
# Final packages (chosen from the search above; see plan.md for the reasoning) and negotiation levers.
CURRENT = dict(b.PACKAGE)
FINAL = {
    "all_in": {  # estimated freight (build_tracker model) + 8% GA tax come out of the $8,000 (default, conservative)
        "Max value for client": {
            "Leatherman® Rev": 24, "Stainless Steel Cup": 100, "The Rebel Umbrella": 50, "Collapsible Can Cooler": 1000,
            "Slim Can Cooler": 300, "Mobile Office Pencil Case": 65, "Tres-Chic Metal Stylus Pen": 500,
            "3-LED Mini Flashlight": 200, "The Madelyn Cotton Canvas Tote Bag": 20},
        "Max profit for us": {
            "Leatherman® Rev": 24, "Stainless Steel Cup": 150, "The Rebel Umbrella": 25, "Collapsible Can Cooler": 1500,
            "Slim Can Cooler": 500, "Mobile Office Pencil Case": 100, "Tres-Chic Metal Stylus Pen": 250,
            "3-LED Mini Flashlight": 100, "The Madelyn Cotton Canvas Tote Bag": 20},
        "Recommended balance": {
            "Leatherman® Rev": 24, "Stainless Steel Cup": 100, "The Rebel Umbrella": 50, "Collapsible Can Cooler": 1000,
            "Slim Can Cooler": 300, "Mobile Office Pencil Case": 65, "Tres-Chic Metal Stylus Pen": 500,
            "3-LED Mini Flashlight": 100, "The Madelyn Cotton Canvas Tote Bag": 20},
    },
    "merch_only": {  # freight & tax billed on top of the $8,000
        "Max value for client": {
            "Leatherman® Rev": 24, "Stainless Steel Cup": 100, "The Rebel Umbrella": 50, "Collapsible Can Cooler": 1250,
            "Slim Can Cooler": 500, "Mobile Office Pencil Case": 65, "Tres-Chic Metal Stylus Pen": 500,
            "3-LED Mini Flashlight": 200, "The Madelyn Cotton Canvas Tote Bag": 50},
        "Max profit for us": {
            "Leatherman® Rev": 24, "Stainless Steel Cup": 100, "The Rebel Umbrella": 25, "Collapsible Can Cooler": 1500,
            "Slim Can Cooler": 500, "Mobile Office Pencil Case": 65, "Tres-Chic Metal Stylus Pen": 1000,
            "3-LED Mini Flashlight": 200, "The Madelyn Cotton Canvas Tote Bag": 50},
        "Recommended balance": {
            "Leatherman® Rev": 24, "Stainless Steel Cup": 150, "The Rebel Umbrella": 50, "Collapsible Can Cooler": 1500,
            "Slim Can Cooler": 300, "Mobile Office Pencil Case": 100, "Tres-Chic Metal Stylus Pen": 750,
            "3-LED Mini Flashlight": 200, "The Madelyn Cotton Canvas Tote Bag": 20},
    },
}
# Upgrade ladder: Recommended (all-in) -> Recommended (if freight & tax are billed on top), in this order.
LADDER = [("Stainless Steel Cup", 150), ("Mobile Office Pencil Case", 100), ("Collapsible Can Cooler", 1500),
          ("3-LED Mini Flashlight", 200), ("Tres-Chic Metal Stylus Pen", 750)]


def levers(pkg):
    """Per line: net-cost saving if the supplier gives end-quantity (best-tier) net cost at our qty, setup-cost
    waiver value, and the client saving if the next price break were honoured at our qty."""
    rows = []
    for n, q in pkg.items():
        d = DATA[n]
        _, price, cost = tier(n, q)
        best_cost = d["tiers"][-1][2]
        rows.append(dict(product=n, qty=q, eqp_cost_saving=round(q * (cost - best_cost), 2),
                         setup_cost_waiver=d["setup"][1], fee_waiver=FEES.get(n, (0, 0))[1]))
    return rows


def write_packages():
    out = {}
    for case, pk in FINAL.items():
        out[case] = {name: evaluate(p) for name, p in pk.items()}
    out["current"] = evaluate(CURRENT)
    pkg, prev, lad = dict(FINAL["all_in"]["Recommended balance"]), None, []
    prev = evaluate(pkg)
    for n, q in LADDER:
        pkg[n] = q
        e = evaluate(pkg)
        lad.append(dict(product=n, to_qty=q, add_client=round(e["merch"] - prev["merch"], 2),
                        add_profit=round(e["profit"] - prev["profit"], 2), cum_merch=e["merch"],
                        cum_merch_only_total=e["grand"]["merch_only"], cum_profit=e["profit"]))
        prev = e
    assert pkg == FINAL["merch_only"]["Recommended balance"]
    out["ladder"] = lad
    out["levers_current"] = levers(CURRENT)
    (HERE / "final_eval.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out
