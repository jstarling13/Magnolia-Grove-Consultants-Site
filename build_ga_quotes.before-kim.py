#!/usr/bin/env python3
"""One-page quotes, in the MopToppers quote layout, for all 23 products in the Georgia Power proposal, plus the
four existing Georgia Power quotes, merged into one PDF with a contents cover.

    python3 build_ga_quotes.py <merge.swift>   -> Georgia-Power-All-Quotes.pdf

Every row is all-in: price per piece including run charges, the one-time setup and any required proof, today's
ESP+ FedEx Ground shipping to Columbus, GA 31904 (freight_nov12.json) and 9% Georgia sales tax on merchandise
plus shipping. Prices are the proposal's (build_pricing.PRODUCTS, ESP+ presentation "Ga power order").
"""
import math
import re
import subprocess
import sys

import build_pricing as bp
import build_quote as bq
import build_tracker as bt

DATE = "November 12, 2026"
OUT = bp.HERE / "Georgia-Power-All-Quotes.pdf"
PARTS = bp.HERE / "quote-parts"

UNITS = {
    "Collapsible Can Cooler": ("cooler", "coolers"), "Neoprene Slim Can Cooler": ("cooler", "coolers"),
    "2L Waterproof Dry Bag": ("bag", "bags"), "Basic Manicure Set": ("set", "sets"),
    "Deluxe First Aid Event Kit": ("kit", "kits"), "Sound Zone Wireless Earbuds": ("set", "sets"),
    "Boxed Cleaner Kit": ("kit", "kits"), "Stainless Steel Cup": ("cup", "cups"),
    "Premium Caddy Golf Towel": ("towel", "towels"), "Leatherman® Rev": ("tool", "tools"),
    "3-LED Mini Flashlight": ("light", "lights"), "Mobile Office Pencil Case": ("case", "cases"),
    '3" × 5" Waterproof Notebook': ("notebook", "notebooks"), "Magnetic Wireless Power Bank": ("power bank", "power banks"),
    "15 Oz. BruMate Muv Fashion Colors": ("mug", "mugs"), "Tres-Chic Metal Stylus Pen": ("pen", "pens"),
    "Platinum Golf Kit": ("kit", "kits"), "The Rebel Umbrella": ("umbrella", "umbrellas"),
    "16 ft Locking Tape Measure": ("tape", "tapes"), "Women's Ponytail Cap": ("cap", "caps"),
    "Men's Relaxed Golf Cap": ("cap", "caps"), "Large Canvas Boat Tote": ("tote", "totes"),
    "Two-Tone Inversion Umbrella": ("umbrella", "umbrellas"),
}
# How the logo goes on, as the supplier prices it (ESP+ imprint data and the Oct 14 fee audit).
LOGO = {
    "Collapsible Can Cooler": "Your logo in full color, dye-sublimated on both sides",
    "Neoprene Slim Can Cooler": "Your logo in full color on a black background",
    "2L Waterproof Dry Bag": 'Screen printed on the front, 2" x 2"',
    "Basic Manicure Set": 'Pad printed on the front, 1.5" x 1"',
    "Deluxe First Aid Event Kit": "Screen printed on the front",
    "Sound Zone Wireless Earbuds": 'Your logo in full color on the case, 0.75" x 0.75"',
    "Boxed Cleaner Kit": "One-color print on the cloth and the bottle label",
    "Stainless Steel Cup": 'Screen printed, 1.57" x 0.78"',
    "Premium Caddy Golf Towel": 'Screen printed, 3" x 13"',
    "Leatherman® Rev": "Laser engraved on the handle",
    "3-LED Mini Flashlight": 'Laser engraved on one side, 0.9" x 0.6"',
    "Mobile Office Pencil Case": "Your logo in full color on the front pocket",
    '3" × 5" Waterproof Notebook': "One-color logo on the cover",
    "Magnetic Wireless Power Bank": "Your logo on the front, one location",
    "15 Oz. BruMate Muv Fashion Colors": "Laser engraved on the mug",
    "Tres-Chic Metal Stylus Pen": "Laser engraved on the barrel",
    "Platinum Golf Kit": "Full color on the balls, ball markers, pouch and brush",
    "The Rebel Umbrella": 'Full-color heat transfer on one panel, 7" x 5"',
    "16 ft Locking Tape Measure": 'Your logo in full color, 1.25" round',
    "Women's Ponytail Cap": 'Heat transfer on the front, 2.5" x 2"',
    "Men's Relaxed Golf Cap": "Embroidered on the front",
    "Large Canvas Boat Tote": 'Your logo in full color on the front, 6" x 6"',
    "Two-Tone Inversion Umbrella": "Full-color heat transfer on the canopy",
}
EXISTING = [("prov1", "Titleist Pro V1 Golf Balls"), ("golfset", "Golf Ball, Poker Chip Marker & Tee Set"),
            ("pen", "MopToppers Screen Cleaner Stylus Pen"), ("stand", "Clear Acrylic Phone Stand")]


def best_photo(p):
    """One photo for the quote panel: an all-colors shot when there is one, else the first photo."""
    for stem, cap in p["photos"]:
        if re.match(r"(all|both)\b", cap.strip(), re.I):
            return stem
    return p["photos"][0][0]


def production(n):
    """Supplier lead time from ESP+ (build_tracker.SHIP), phrased like the other quotes."""
    lead = bt.SHIP[n]["lead"]
    if n == "Men's Relaxed Golf Cap":
        lead = "7-10 business days"
    if not lead[0].isdigit():
        return "Confirmed with the supplier when you order"
    lead = re.sub(r"\s+after (art approval|proof)$", "", lead)
    return f"{lead} after art approval, plus transit"


def config(p):
    n = p["name"]
    unit, units = UNITS[n]
    tiers = bp.shown_tiers(p)
    setup_cost = bt.DATA[n]["setup"][1]
    proof_client, proof_cost = bt.proof(n)
    rows = []
    for lo, _, _ in tiers:
        _, cost = bt.line(n, lo)
        rows.append((lo, bp.each_at(p, lo), (cost - setup_cost - proof_cost) / lo))
    setup, proof = p["incl"][0][1], p.get("proof", 0)
    fees = [f"one-time {bp.fee(v)} {w}" for v, w in ((setup, "setup"), (proof, "proof")) if v]
    fees_note = ("Merchandise includes the " + " and ".join(fees) + "." if fees
                 else "No setup or other one-time fees.")
    if p["incl"][0][2]:
        fees_note += " The per-piece price includes the logo run charge."
    colors = p["colors"]
    shown = ", ".join(colors[:bp.MAX_COLORS]) + (f", +{len(colors) - bp.MAX_COLORS} more" if len(colors) > bp.MAX_COLORS else "")
    f = bq.FREIGHT_NOV12[n]
    ship_term = ("Shipping", "Included in the price") if f.get("included") else ("Ships from", f["from"])
    c = dict(
        date=DATE, out=f"quote-{re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')}",
        name=n, summary=p["summary"],
        details=[("Colors", shown), ("Logo", LOGO[n])],
        unit=unit, units=units, sub=None, tiers=rows, setup=(setup + proof, setup_cost + proof_cost),
        quantities=[t[0] for t in tiers], photos=[(best_photo(p), "")],
        fees_note=fees_note,
        terms=[("Production", production(n)),
               ("Ships to", "Columbus, GA 31904"), ship_term,
               ("Ordering", f"Any quantity from {tiers[0][0]:,} {units} up")])
    if f.get("included"):
        c["ship_included"] = True
    else:
        c["ship_key"] = n
    return c


# Page order (Nov 12): most likely to buy first, least likely last; inside each group, the order is set to steer
# toward our better-margin items. Internal only: the PDF shows no labels or ranking.
#  1. Items Georgia Power asked us to quote after the proposal (highest intent). Pro V1 (29% margin) sits right
#     before the golf set (39%) as a price anchor, so the $10 set reads as the better value.
#  2. Proposal items the client said they love / set floors for, highest margin and dollars first; the $66 Leatherman
#     leads the giveaways so the coolers, totes and lights after it feel inexpensive.
#  3. Other proposal items that fit the budget, best margin first.
#  4. Premium items we advised against for this budget: least likely, last.
ORDER = [
    "Clear Acrylic Phone Stand", "MopToppers Screen Cleaner Stylus Pen", "Titleist Pro V1 Golf Balls",
    "Golf Ball, Poker Chip Marker & Tee Set",
    "Two-Tone Inversion Umbrella", "Leatherman® Rev", "Collapsible Can Cooler", "Neoprene Slim Can Cooler",
    "Large Canvas Boat Tote", "3-LED Mini Flashlight", "Stainless Steel Cup", "Tres-Chic Metal Stylus Pen",
    "Mobile Office Pencil Case",
    "Men's Relaxed Golf Cap", "Women's Ponytail Cap", "16 ft Locking Tape Measure", "Premium Caddy Golf Towel",
    "The Rebel Umbrella", "Basic Manicure Set", "Deluxe First Aid Event Kit", "Boxed Cleaner Kit",
    "2L Waterproof Dry Bag", '3" × 5" Waterproof Notebook',
    "Platinum Golf Kit", "15 Oz. BruMate Muv Fashion Colors", "Sound Zone Wireless Earbuds",
    "Magnetic Wireless Power Bank",
]


def main():
    merge = sys.argv[1]
    keys = []
    for p in bp.client_products():
        k = "ga-" + p["name"]
        bq.QUOTES[k] = config(p)
        keys.append((k, p["name"]))
    keys += EXISTING
    assert sorted(l for _, l in keys) == sorted(ORDER), set(l for _, l in keys) ^ set(ORDER)
    keys.sort(key=lambda kl: ORDER.index(kl[1]))
    for k, _ in keys:
        bq.build(k)
    # contents cover
    total = 1 + len(keys)
    rows = ""
    for i, (k, label) in enumerate(keys, 1):
        c = bq.QUOTES[k]
        opts = [bq.option(c, q) for q in c["quantities"]]
        qs = f"{opts[0]['q']:,}" + (f" to {opts[-1]['q']:,}" if len(opts) > 1 else "")
        rows += (f'<tr><td class="n">{i:02d}</td><td class="nm">{bp.e(label)}</td><td class="q">{qs} {c["units"]}</td>'
                 f'<td class="q">{bp.money(opts[0]["grand"])}</td><td class="q">{i + 1}</td></tr>')
    logo = bp.logo_uri()
    cover = f"""
<div class="title">
  <div class="lead">
    <img class="logo" src="{logo}" alt="Georgia Power">
    <div class="doc"><h1>Quotes</h1><p class="sub">Promotional Merchandise</p></div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>Georgia Power</dd></div>
    <div><dt>Prepared by</dt><dd>{bp.e(bp.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{DATE}</dd></div>
    <div><dt>Quotes</dt><dd>{len(keys)}</dd></div>
  </dl>
</div>
<section class="inside">
  <p>One quote per product. Every estimated total includes your logo, setup and all other fees, estimated
  shipping to Columbus, GA 31904 and 9% Georgia sales tax. Pick the items and quantities you'd like and we'll confirm the
  artwork and send the final invoice.</p>
</section>
<table class="plist toc">
  <thead><tr><th>No.</th><th>Product</th><th class="r">Quantities quoted</th><th class="r">Estimated total from</th><th class="r">Page</th></tr></thead>
  <tbody>{rows}</tbody>
</table>"""
    css = bq.CSS + """
.inside { margin-top: 12pt; } .inside p { font-size: 9.4pt; line-height: 1.45; max-width: 7in; }
table.toc { margin-top: 12pt; font-size: 8.6pt; } table.toc td { padding: 2.4pt 5pt; }
"""
    page = (f'<div class="page first"><main>{cover}</main><footer><span></span><span>Page 1 of {total}</span></footer></div>')
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Georgia Power Quotes</title>'
           f'<style>{css}</style></head><body>{page}</body></html>')
    PARTS.mkdir(exist_ok=True)
    parts = []

    def render(html, stem):
        h, pdf = PARTS / f"{stem}.html", PARTS / f"{stem}.pdf"
        h.write_text(html, encoding="utf-8")
        pdf.unlink(missing_ok=True)
        subprocess.run([bp.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", h.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not pdf.exists():
            raise SystemExit(f"no PDF for {stem}")
        parts.append(str(pdf))

    render(doc, "00-cover")
    for i, (k, _) in enumerate(keys, 1):
        html = (bp.HERE / f'{bq.QUOTES[k]["out"]}.html').read_text(encoding="utf-8")
        for bad in ("ecommend", "Robert"):
            if bad in html:
                raise SystemExit(f"{bad!r} in {k}")
        render(html.replace("Page 1 of 1", f"Page {i + 1} of {total}"), f"{i:02d}")
    for bad in ("ecommend", "Robert"):
        if bad in doc:
            raise SystemExit(f"{bad!r} on the cover")
    subprocess.run(["swift", merge, str(OUT), *parts], check=True)
    print(f"wrote {OUT.name}: {total} pages")


if __name__ == "__main__":
    main()
