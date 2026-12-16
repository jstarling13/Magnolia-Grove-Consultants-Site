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


def photo(stem):
    """Jacob's GA Power logo mockup (photos/<stem>-gapower.jpg) when it exists, else the supplier photo."""
    for suffix in ("-gapower-all", "-gapower"):  # all-colors composite first, then the single mockup
        if (bp.PHOTOS / f"{stem}{suffix}.jpg").exists():
            return stem + suffix
    return stem


def new_quote(key, name, summary, colors, logo, unit, units, tiers, setup, quantities, production, sub=None,
              fees_note=None):
    """A quote for an item added after Kim Tharp's Nov 12 email. tiers: (min qty, price incl. run charge, cost)."""
    f = bq.FREIGHT_NOV12[key]
    c = dict(date=DATE, out=f"quote-{key}", name=name, summary=summary,
             details=[("Colors", colors), ("Logo", logo)], unit=unit, units=units, sub=sub, tiers=tiers,
             setup=setup, quantities=quantities, photos=[(photo(f"42-{key}"), "")], ship_key=key,
             fees_note=fees_note or (f"Merchandise includes the one-time {bp.fee(setup[0])} setup."
                                     if setup[0] else "No setup or other one-time fees."),
             terms=[("Production", production), ("Ships to", "Columbus, GA 31904"), ("Ships from", f["from"]),
                    ("Ordering", f"Any quantity from {tiers[0][0]:,} {units} up")])
    if sub is None:
        c["sub"] = None
    return c


# Added Nov 12 for Kim Tharp's email (budget now $10,000; 48 boxes of Callaway balls, 50 Rebel umbrellas, a cooler,
# smaller boat totes, keep the BruMate). All read in ESP+ on Nov 12, 2026; freight in freight_nov12.json.
REQ = lambda q: (lambda n: "Requested quantity" if n == q else None)
NEW = {
    # Pro Golf Premiums 642126312 (ESP+ 550301132). Full color, 1 location included; no setup listed. 7-10 days.
    "Callaway Chrome Soft Golf Balls": ("callaway-chrome", dict(
        name="Callaway Chrome Soft Golf Balls",
        summary="Callaway's tour-level Chrome Soft ball, 12 white balls per box, each printed with your full-color logo.",
        colors="White, 12 balls per box", logo="Your logo in full color on every ball",
        unit="box", units="boxes", sub=lambda q: f"{q * 12:,} balls, requested quantity" if q == 48 else f"{q * 12:,} balls",
        tiers=[(12, 69.07, 48.349), (24, 68.36, 47.852), (48, 66.93, 46.851), (120, 65.50, 45.85)],
        setup=(0.0, 0.0), quantities=[48], production="7-10 business days after art approval, plus transit")),
    # Pro Golf Premiums 641936212 (ESP+ 551795776). Up to 5 imprint colors included (the GA Power logo is 5 colors).
    "Callaway Supersoft Golf Balls": ("callaway-supersoft", dict(
        name="Callaway Supersoft Golf Balls",
        summary="Callaway's soft, long, straight Supersoft ball, 12 white balls per box, each printed with your logo.",
        colors="White, 12 balls per box", logo="Your logo in its full colors (up to 5) on every ball",
        unit="box", units="boxes", sub=lambda q: f"{q * 12:,} balls, requested quantity" if q == 48 else f"{q * 12:,} balls",
        tiers=[(12, 36.01, 25.207), (24, 35.30, 24.71), (48, 33.87, 23.709), (120, 32.44, 22.708)],
        setup=(0.0, 0.0), quantities=[48], production="7-10 business days after art approval, plus transit")),
    # Hit 35116 (ESP+ 555470501). Transfer front: $50 setup (cost $40) + $0.50 run (cost $0.40). 5 days. Largo, FL.
    "Kool Pak 36-Can Cooler Backpack": ("koolpak-36", dict(
        name="Kool Pak 36-Can Cooler Backpack",
        summary="A 36-can insulated cooler backpack with a leak-resistant lining, padded shoulder straps and a carry handle.",
        colors="Black, Gray, Red, Royal Blue", logo='Your logo in full color on the front, 3.5" x 4.5"',
        unit="backpack", units="backpacks",
        tiers=[(20, 41.96 + 0.50, 25.176 + 0.40), (50, 36.49 + 0.50, 21.894 + 0.40), (100, 31.73 + 0.50, 19.038 + 0.40),
               (250, 27.59 + 0.50, 16.554 + 0.40), (500, 23.99 + 0.50, 14.394 + 0.40)],
        setup=(50.0, 40.0), quantities=[20, 50, 100, 250], production="5 business days after art approval, plus transit",
        fees_note="Merchandise includes the one-time $50 setup. The per-piece price includes the logo run charge.")),
    # Hit 35115 (ESP+ 555755464). Transfer pocket: $95 setup (cost $76) + $0.65 run (cost $0.52).
    "Kool Pak 12-Can Cooler Bag": ("koolpak-12", dict(
        name="Kool Pak 12-Can Cooler Bag",
        summary="A 12-can insulated cooler bag with a leak-resistant lining, front pocket and adjustable shoulder strap.",
        colors="Black, Gray, Red, Royal Blue", logo='Your logo in full color on the front pocket, 3" x 4.5"',
        unit="bag", units="bags",
        tiers=[(40, 27.12 + 0.65, 16.272 + 0.52), (120, 23.58 + 0.65, 14.148 + 0.52), (240, 20.50 + 0.65, 12.30 + 0.52),
               (360, 17.83 + 0.65, 10.698 + 0.52), (480, 15.50 + 0.65, 9.30 + 0.52)],
        setup=(95.0, 76.0), quantities=[40, 120, 240, 480], production="5 business days after art approval, plus transit",
        fees_note="Merchandise includes the one-time $95 setup. The per-piece price includes the logo run charge.")),
    # Hit 35079 (ESP+ 555832683). Transfer side: $95 setup (cost $76) + $0.65 run (cost $0.52).
    "Sydney 12-Can Cooler Tote": ("sydney-cooler", dict(
        name="Sydney 12-Can Cooler Tote",
        summary="A 12-can insulated cooler tote made from recycled material, with a leak-resistant lining and 31\" carry handles.",
        colors="Black, Royal Blue/Black", logo='Your logo in full color on the side, 4" x 7"',
        unit="tote", units="totes",
        tiers=[(50, 14.88 + 0.65, 8.928 + 0.52), (100, 12.94 + 0.65, 7.764 + 0.52), (250, 11.25 + 0.65, 6.75 + 0.52),
               (500, 9.78 + 0.65, 5.868 + 0.52), (1000, 8.50 + 0.65, 5.10 + 0.52)],
        setup=(95.0, 76.0), quantities=[50, 100, 250, 500], production="5 business days after art approval, plus transit",
        fees_note="Merchandise includes the one-time $95 setup. The per-piece price includes the logo run charge.")),
    # Hit 3251 (ESP+ 6752277). Transfer front: $95 setup (cost $76); ESP+ lists two run charges ($0.65 and $1.30) -
    # the higher one is used so the price holds.
    "Small Canvas Yacht Tote": ("yacht-tote-small", dict(
        name="Small Canvas Yacht Tote",
        summary='A smaller version of the boat tote in the same heavyweight 24 oz cotton canvas: 12" W x 15" H x 4.75" D, '
                'with 22" handles and an outside pocket.',
        colors="Natural, Navy Blue", logo='Your logo in full color on the front, 3.5" x 4.5"',
        unit="tote", units="totes",
        tiers=[(25, 20.55 + 1.30, 12.33 + 1.04), (50, 17.87 + 1.30, 10.722 + 1.04), (100, 15.54 + 1.30, 9.324 + 1.04),
               (250, 13.51 + 1.30, 8.106 + 1.04), (500, 11.75 + 1.30, 7.05 + 1.04)],
        setup=(95.0, 76.0), quantities=[25, 50, 100, 250], production="5 business days after art approval, plus transit",
        fees_note="Merchandise includes the one-time $95 setup. The per-piece price includes the logo run charge.")),
    # Bagworld ST2502 (ESP+ 555647186). Full-color grid (150 minimum) includes the imprint; $99 setup (cost $79.20).
    "Mini Canvas Boat Tote": ("mini-boat-tote", dict(
        name="Mini Canvas Boat Tote",
        summary='A mini 10 oz cotton canvas boat tote, 13" W x 11.5" H x 6" D, with an open front pocket and a colored bottom.',
        colors="Natural with Royal Blue, Navy or Black trim", logo="Your logo in full color on the front",
        unit="tote", units="totes",
        tiers=[(150, 8.64, 5.184), (250, 8.33, 4.998), (500, 8.04, 4.824), (1000, 7.76, 4.656)],
        setup=(99.0, 79.20), quantities=[150, 250, 500], production="5-7 business days after art approval, plus transit")),
}


# Page order (Nov 12, after Kim Tharp's email): most likely to buy first, least likely last; inside each group the
# order steers toward our better-margin items. Internal only: the PDF shows no labels or ranking.
#  1. What Kim asked for today. Rebel 50 and the Callaway balls first. Chrome Soft (about $20 a box to us) comes before
#     Supersoft (about $10) so the premium ball is the reference point. BruMate next. Coolers go from the $42 backpack
#     down to the $16 tote so each one after the first feels cheaper; the smaller totes follow the same way.
#  2. Items they asked us to quote after the proposal. Pro V1 sits right before the golf set as a price anchor.
#  3. Proposal items they said they love; the $66 Leatherman leads the giveaways so what follows feels inexpensive.
#  4. Other proposal items that fit the budget, best margin first.
#  5. Premium items we advised against for the budget: least likely, last.
ORDER = [
    "The Rebel Umbrella", "Callaway Chrome Soft Golf Balls", "Callaway Supersoft Golf Balls",
    "15 Oz. BruMate Muv Fashion Colors",
    "Kool Pak 36-Can Cooler Backpack", "Kool Pak 12-Can Cooler Bag", "Sydney 12-Can Cooler Tote",
    "Large Canvas Boat Tote", "Small Canvas Yacht Tote", "Mini Canvas Boat Tote",
    "Clear Acrylic Phone Stand", "MopToppers Screen Cleaner Stylus Pen", "Titleist Pro V1 Golf Balls",
    "Golf Ball, Poker Chip Marker & Tee Set",
    "Two-Tone Inversion Umbrella", "Leatherman® Rev", "Collapsible Can Cooler", "Neoprene Slim Can Cooler",
    "3-LED Mini Flashlight", "Stainless Steel Cup", "Tres-Chic Metal Stylus Pen", "Mobile Office Pencil Case",
    "Men's Relaxed Golf Cap", "Women's Ponytail Cap", "16 ft Locking Tape Measure", "Premium Caddy Golf Towel",
    "Basic Manicure Set", "Deluxe First Aid Event Kit", "Boxed Cleaner Kit", "2L Waterproof Dry Bag",
    '3" × 5" Waterproof Notebook',
    "Platinum Golf Kit", "Sound Zone Wireless Earbuds", "Magnetic Wireless Power Bank",
]


def main():
    merge = sys.argv[1]
    keys = []
    for p in bp.client_products():
        k = "ga-" + p["name"]
        bq.QUOTES[k] = config(p)
        keys.append((k, p["name"]))
    keys += EXISTING
    for label, (key, kw) in NEW.items():
        bq.QUOTES["new-" + key] = new_quote(key, **{k: v for k, v in kw.items()})
        keys.append(("new-" + key, label))
    # Kim asked for 50 Rebel umbrellas: quote only that quantity.
    reb = bq.QUOTES["ga-The Rebel Umbrella"]
    reb["quantities"], reb["sub"] = [50], REQ(50)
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
table.toc { margin-top: 10pt; font-size: 8.2pt; } table.toc td { padding: 1.1pt 5pt; line-height: 1.3; }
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
