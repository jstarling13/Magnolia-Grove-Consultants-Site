"""Per-item freight estimates from the freight study (strategy/freight_estimates*.json), shared by
build_tracker.py and strategy/stress_test.py. Standard library only.

Each file is a list of {item, qty, ship_from, cartons, units_per_carton, billable_lb_per_carton, estimate_low,
estimate_expected, estimate_high, confidence, sources, notes} (a dict wrapping such a list, or a dict keyed by item
name, is accepted too). Item names are mapped to build_pricing product names by keyword rules, then fuzzy match.
Files that do not exist are skipped, so everything works with zero, one or all files present. When the same product
appears in more than one file, the entry with the higher confidence wins (ties: the most recently modified file).

Freight levels: "cheapest" (DEFAULT, user decision Oct 14: the cheapest shipping option for every item = $0 where
the price includes shipping or the supplier's standard US shipping is free, otherwise the study's Expected figure,
i.e. FedEx Ground list + fuel from the ESP+ calculator, no account discount), "low" (upside case), "expected", "high".

Scaling: when the ordered quantity differs from the quantity the study priced, the estimate is scaled linearly by
cartons: estimate x ROUNDUP(qty / units_per_carton) / study cartons.
"""
import difflib
import json
import math
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREIGHT_DIR = Path(os.environ.get("FREIGHT_DIR", HERE / "strategy"))
FILES = ("freight_estimates_part1.json", "freight_estimates_part2.json", "freight_estimates.json")
LEVELS = ("cheapest", "low", "expected", "high")
LEVEL_LABEL = {"cheapest": "Cheapest option", "low": "Low", "expected": "Expected", "high": "High"}
# Products WITHOUT a study estimate: the fallback estimate (band model in the tracker, % of merchandise in the stress
# test) is multiplied by these factors for each freight scenario. Editable in the tracker.
FALLBACK_FACTOR = {"cheapest": 1.0, "low": 0.85, "expected": 1.0, "high": 1.5}
# Freight $0 at EVERY level: the supplier's price includes shipping to one mainland-US location (ESP+).
INCLUDED = {"Two-Tone Inversion Umbrella": "Brand It price includes shipping to one mainland-US location (ESP+)",
            "Slim Can Cooler": "First Stage price includes shipping (ESP+: '1 color 1 location logo imprint and shipping cost')"}
# Freight $0 at the CHEAPEST level only: the supplier's standard US shipping is free (choose the 7-day / standard option).
FREE_STANDARD = {"Collapsible Can Cooler": "WBPromotion: standard US shipping free (choose the 7-day option); "
                                           "https://www.wbpromotion.com/shipping-delivery-policy",
                 "Full-Color Slim Can Cooler": "WBPromotion: standard US shipping free (choose the 7-day option); "
                                               "https://www.wbpromotion.com/shipping-delivery-policy",
                 "Neoprene Slim Can Cooler": "WBPromotion: standard US shipping free (choose the 7-day option); "
                                             "https://www.wbpromotion.com/shipping-delivery-policy"}
# Items with no study estimate yet: a manual estimate. The WB neoprene slim (500 pcs, about 2 cartons from the same
# WBPromotion source) uses the study figures for the WB collapsible coolers' 2-carton shipment.
MANUAL = {"Neoprene Slim Can Cooler": dict(qty=500, units_per_carton=250, cartons=2, low=0.0, expected=116.0, high=350.0,
                                           confidence="low", note="manual: same as the WB collapsible 2-carton study estimate")}
_CONF = {"high": 3, "medium": 2, "med": 2, "moderate": 2, "low": 1}


def conf_rank(text):
    """'high' 3, 'medium-high' 2.5, 'medium' 2, 'medium-low' 1.5, 'low' 1, unknown 0."""
    words = [_CONF[w] for w in re.split(r"[^a-z]+", str(text).lower()) if w in _CONF]
    return sum(words) / len(words) if words else 0


def r2(v):
    return round(v + 1e-9, 2)


# (target product, predicate on the lower-cased item text), checked in order: most specific first
_RULES = [
    ("The Rebel Inverted Umbrella", lambda t: "i promotion" in t or "ipbx160a" in t or ("inverted" in t and "umbrella" in t)),
    ("Two-Tone Inversion Umbrella", lambda t: "brand it" in t or "two-tone" in t or "two tone" in t or "inversion" in t),
    ("The Rebel Umbrella", lambda t: "peerless" in t or ("rebel" in t and "umbrella" in t)),
    ("Leatherman® Rev", lambda t: "leatherman" in t),
    ("Stainless Steel Cup", lambda t: "stainless" in t),
    ("Collapsible Can Cooler", lambda t: "collapsible" in t),
    ("Full-Color Slim Can Cooler", lambda t: "slim" in t and ("full-color" in t or "full color" in t or "wbpromotion" in t
                                                              or "wb promotion" in t)),
    ("Slim Can Cooler", lambda t: "first stage" in t or "fs50" in t or "slim" in t),
    ("Mobile Office Pencil Case", lambda t: "pencil" in t),
    ("Tres-Chic Metal Stylus Pen", lambda t: "tres-chic" in t or "tres chic" in t or "stylus" in t or re.search(r"\bpens?\b", t)),
    ("3-LED Mini Flashlight", lambda t: "flashlight" in t),
    ("The Madelyn Cotton Canvas Tote Bag", lambda t: "madelyn" in t),
    ("Large Canvas Boat Tote", lambda t: "tote" in t and ("large" in t or "premium imprint" in t or "boat" in t)),
]


def canonical(item, names, extra=""):
    """Product name in `names` for a study item name, or None."""
    if not item:
        return None
    low = {n.lower(): n for n in names}
    if item.strip().lower() in low:
        return low[item.strip().lower()]
    text = f"{item} {extra}".lower()
    for target, pred in _RULES:
        if target in names and pred(text):
            return target
    close = difflib.get_close_matches(item.lower(), list(low), n=1, cutoff=0.6)
    return low[close[0]] if close else None


def _num(v):
    if isinstance(v, bool) or v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v) if math.isfinite(v) else None
    m = re.search(r"-?\d[\d,]*\.?\d*", str(v))
    return float(m.group(0).replace(",", "")) if m else None


def _text(v):
    if v is None:
        return ""
    if isinstance(v, (list, tuple)):
        return "; ".join(t for t in (_text(x) for x in v) if t)
    if isinstance(v, dict):
        parts = [str(v[k]) for k in ("title", "name", "label", "source", "description") if v.get(k)]
        url = v.get("url") or v.get("link")
        return " - ".join(parts + ([str(url)] if url else [])) or json.dumps(v, ensure_ascii=False)
    return str(v)


def _records(data):
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    if isinstance(data, dict):
        for k in ("estimates", "items", "freight_estimates", "results", "data"):
            if isinstance(data.get(k), list):
                return _records(data[k])
        if all(isinstance(v, dict) for v in data.values()):  # {item name: record}
            return [dict(v, item=v.get("item", k)) for k, v in data.items()]
    return []


def load(names, carton_units=None, folder=None, verbose=True, ids=None):
    """({product name: estimate dict}, [log lines]). carton_units: {name: units per carton} fallback.
    ids: {ESP+ presentation id: name}; an item text containing "pres <id>" maps by id first."""
    folder = Path(folder) if folder else FREIGHT_DIR
    carton_units = carton_units or {}
    out, log = {}, []
    files = sorted((folder / f for f in FILES if (folder / f).exists()), key=lambda p: p.stat().st_mtime)
    if not files:
        log.append(f"no freight study files in {folder} (looked for {', '.join(FILES)})")
    for path in files:
        try:
            recs = _records(json.loads(path.read_text()))
        except Exception as e:  # malformed / half-written file: skip it, keep going
            log.append(f"{path.name}: could not read ({e}); skipped")
            continue
        used = 0
        for rec in recs:
            item = str(rec.get("item") or rec.get("name") or rec.get("product") or "").strip()
            m = re.search(r"\b(5\d{8})\b", item)
            name = (ids or {}).get(int(m.group(1))) if m else None
            name = name if name in names else canonical(item, names, " ".join(str(rec.get(k, "")) for k in ("supplier", "vendor")))
            if not name:
                log.append(f"{path.name}: item {item!r} matches no product; ignored")
                continue
            est = {lv: _num(rec.get(f"estimate_{lv}", rec.get(lv))) for lv in LEVELS}
            if est["expected"] is None:
                known = [v for v in (est["low"], est["high"]) if v is not None]
                if not known:
                    log.append(f"{path.name}: {item!r} has no estimate values; ignored")
                    continue
                est["expected"] = sum(known) / len(known)
            est["low"] = est["expected"] if est["low"] is None else est["low"]
            est["high"] = est["expected"] if est["high"] is None else est["high"]
            if not est["low"] <= est["expected"] <= est["high"]:
                log.append(f"{path.name}: {item!r} low/expected/high not in order ({est}); used as given")
            qty = _num(rec.get("qty", rec.get("quantity")))
            upc = _num(rec.get("units_per_carton"))
            cartons = _num(rec.get("cartons"))
            if not upc and qty and cartons:
                upc = math.ceil(qty / cartons)
            if not upc:
                upc = carton_units.get(name)
            if not cartons and qty and upc:
                cartons = math.ceil(qty / upc)
            if not upc or not cartons:
                log.append(f"{path.name}: {item!r} lacks cartons / units per carton; cannot scale, ignored")
                continue
            conf = conf_rank(_text(rec.get("confidence")))
            if name in out:
                if conf < out[name]["_rank"]:
                    log.append(f"{name}: kept {out[name]['file']} ({out[name]['confidence']} confidence) over "
                               f"{path.name} ({_text(rec.get('confidence'))})")
                    continue
                log.append(f"{name}: estimate in {out[name]['file']} replaced by {path.name} "
                           f"({'higher confidence' if conf > out[name]['_rank'] else 'same confidence, newer file'})")
            out[name] = dict(_rank=conf, item=item, file=path.name, qty=int(qty) if qty else None, units_per_carton=upc,
                             cartons=cartons, billable_lb=_num(rec.get("billable_lb_per_carton")),
                             ship_from=_text(rec.get("ship_from")), low=est["low"], expected=est["expected"],
                             high=est["high"], confidence=_text(rec.get("confidence")),
                             method=_text(rec.get("method") or rec.get("basis")), sources=_text(rec.get("sources")),
                             notes=_text(rec.get("notes")))
            used += 1
        log.append(f"{path.name}: {used} of {len(recs)} estimates used")
    for name, rec in MANUAL.items():
        if name in names and name not in out:
            out[name] = dict(_rank=0.5, item=name, file="manual estimate", billable_lb=None, ship_from="WBPromotion (TX/China)",
                             method=rec["note"], sources="", notes=rec["note"], **{k: v for k, v in rec.items() if k != "note"})
            log.append(f"{name}: {rec['note']}")
    if verbose:
        for line in log:
            print("[freight]", line)
    return out, log


def at_qty(rec, q, level="expected"):
    """Study estimate for `level` at quantity q, scaled by cartons when q differs from the study quantity.
    ("cheapest" uses the Expected figure; the $0 free/included cases are applied by item_freight.)"""
    if not q or q <= 0:
        return 0.0
    base = rec["expected" if level == "cheapest" else level]
    if rec.get("qty") is not None and q == rec["qty"]:
        return base
    return r2(base * math.ceil(q / rec["units_per_carton"]) / rec["cartons"])


def item_freight(name, q, level, estimates, fallback_expected):
    """Freight for one item at one level: $0 if included / free (cheapest), else the study, else fallback x factor."""
    if not q or q <= 0 or name in INCLUDED:
        return 0.0
    if level == "cheapest" and name in FREE_STANDARD:
        return 0.0
    if name in estimates:
        return at_qty(estimates[name], q, level)
    return r2(fallback_expected * FALLBACK_FACTOR[level])
