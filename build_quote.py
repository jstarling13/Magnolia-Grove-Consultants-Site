#!/usr/bin/env python3
"""One-page product quotes for Georgia Power, in the same format as the proposal (build_pricing.py).

    python3 build_quote.py prov1      -> Georgia-Power-Pro-V1-Quote.pdf
    python3 build_quote.py golfset    -> Georgia-Power-Golf-Set-Quote.pdf

Each quote shows one row per quantity: price per unit, merchandise (with the one-time setup), estimated shipping,
Georgia sales tax (9%, ZIP 31904, freight taxable) and the estimated total. Shipping is the deal tracker's band model
(build_tracker.py) at the Expected level; carton contents are estimates where ESP+ does not give usable carton data.
"""
import base64
import json
import math
import subprocess
import sys

import build_pricing as b

# Band model (build_tracker.BANDS): $ base per carton, $ per billable lb, by distance from the ship point to 31904
LONG_BAND, MID_BAND = (16.00, 0.65), (14.00, 0.45)   # 801-1,500 mi / 301-800 mi
CROSS_BAND = (18.00, 0.85)                           # 1,501+ mi or ship point unknown
MIN_SHIPMENT, DIM_DIVISOR = 15.00, 139

QUOTES = {
    # Ball Pro FGB0083, CPN-207051660 (ESP+, read Oct 29, 2026). Priced per box of 12; base price includes a full-color
    # (1-4 color pad print) logo in one location; $50 setup. Ships from Fairhaven, MA (about 1,050 mi). ESP+ gives only the
    # box (7.5 x 5.25 x 1.75 in, 24 oz), so the carton (24 boxes, 37 lb, 16 x 12 x 9 in) is an estimate.
    "prov1": dict(
        date="November 12, 2026", out="Georgia-Power-Pro-V1-Quote",
        name="Titleist Pro V1 Golf Balls",
        summary="The #1 ball in golf: Titleist Pro V1, 12 white balls per box, each ball printed with your full-color logo.",
        details=[("Ball", "White, 12 per box"), ("Logo", "Full color, one location on every ball")],
        unit="box", units="boxes", sub=lambda q: f"{q * 12:,} balls",
        tiers=[(12, 71.00, 49.70), (24, 70.29, 49.203), (48, 68.86, 48.202)],   # (min qty, price, our cost)
        setup=(50.00, 40.00), quantities=[12, 24, 48], photos=[("25-prov1", "")],
        carton=(24, 37.0, (16, 12, 9)), band=LONG_BAND, ship_key="prov1",
        terms=[("Production", "14 business days after art approval"), ("Ships to", "Columbus, GA 31904"),
               ("Ships from", "Golden Valley, MN"), ("Ordering", "Sold by the box (12 balls); any quantity from 12 boxes up")]),
    # imprintID GTGS042, CPN-562632318 (ESP+, read Nov 2, 2026). Price includes a full-color digital print in one location;
    # $50 imprint charge per order. Ships from Manassas, VA (about 650 mi). ESP+ lists 288 per carton at 9 lb in a
    # 6 x 12 x 8 in box, which cannot hold 288 tubes, so the carton (48 tubes, 12 lb, 16 x 12 x 14 in) is an estimate.
    "golfset": dict(
        date="November 12, 2026", out="Georgia-Power-Golf-Set-Quote",
        name="Golf Ball, Poker Chip Marker & Tee Set",
        summary="A clear gift tube with a golf ball, a poker-chip ball marker and 12 tees, all with your full-color logo.",
        details=[("Contents", "1 golf ball, 1 poker-chip ball marker, 12 tees"),
                 ("Logo", "Full color on the ball, marker and tees")],
        unit="set", units="sets", sub=None,
        tiers=[(72, 10.44, 6.264), (144, 10.24, 6.144), (288, 10.05, 6.03), (576, 9.85, 5.91)],
        setup=(50.00, 40.00), quantities=[72, 144, 288, 576], photos=[("26-golf-set", "")],
        carton=(48, 12.0, (16, 12, 14)), band=MID_BAND, ship_key="golfset",
        terms=[("Production", "5-7 business days after art approval, plus transit"), ("Ships to", "Columbus, GA 31904"),
               ("Ships from", "Manassas, VA"), ("Ordering", "Any quantity from 72 sets up")]),
    # SC Promo AJK045, CPN-560500572 (ESP+, read Nov 9, 2026). 59" x 27.5" 190T silver-coated polyester, full-surface
    # digital sublimation; $50 setup (no margin on it). Priced on ocean shipping from China, production 50 business days
    # (rush 15). Carton: 150 per carton, 45 lb, 20 x 15 x 10 in. ESP+ does not say whether freight is included, so a
    # conservative cross-country estimate to Miami is shown. Bullet USA is a distributor (resale), so no sales tax line.
    # Prime Line PL-1785 MopToppers Screen Cleaner with Stylus Pen (ESP+ 551984858, read Nov 10, 2026). Pad print only
    # (full-color process: No); base price includes 1 color, each added color is a $0.25 run charge (cost $0.20). The Georgia
    # Power logo is 5 spot colors (red, light blue, dark blue, green, gray), so 4 added colors = +$1.00 a pen (cost +$0.80).
    # Setup $30 per order (cost $24). Imprint area 0.32" x 1.38". Production 7 business days. Ships from Gaffney, SC
    # (about 300 mi). 1,000 per case, 37.5 lb, 18 x 16 x 14 in.
    "pen": dict(
        date="November 12, 2026", out="Georgia-Power-MopToppers-Pen-Quote",
        name="MopToppers Screen Cleaner Stylus Pen",
        summary="A fun, smiling stylus pen whose mop top wipes phone and tablet screens clean, with your logo on the barrel.",
        details=[("Pen", "Burgundy barrel with a microfiber mop top and stylus tip"),
                 ("Logo", "Your logo in its full colors, printed on the barrel")],
        unit="pen", units="pens", sub=None,
        tiers=[(250, 3.59, 2.354), (1200, 3.49, 2.294), (2600, 3.39, 2.234), (5200, 3.26, 2.156)],
        setup=(30.00, 24.00), quantities=[250, 1200, 2600, 5200], photos=[("29-pen-gapower", "")],
        carton=(1000, 37.5, (18, 16, 14)), band=MID_BAND, ship_key="pen",
        terms=[("Production", "7 business days after art approval, plus transit"), ("Ships to", "Columbus, GA 31904"),
               ("Ships from", "Bridgeport, CT"), ("Ordering", "Any quantity from 250 pens up")]),
    # Morris Magnets (Laser Cuts line) PLAQUE-AUAB, 2" x 3" size PLAQUE-AUAB6 (ESP+ 555223973, read Nov 11, 2026). UV
    # full-color print direct on 1/4" clear acrylic, slotted clear base. Setup $75 per order (cost $45). Production 7-10
    # business days, rush 2-5 (quoted on request). FOB Monroe, WA. Standard 10% over/under run; exact quantity is a $60
    # option (cost $30). Shipping is a ground estimate (about 2 lb in one small box).
    # VIP Logo Inc VPJHNX065 Transparent acrylic holder (ESP+ 555991663, read Nov 11, 2026). One bent piece of clear
    # acrylic, 2.95 x 3.54 x 4.13 in. Full color available; price includes 1 color/1 location, shipping and duty. Setup $50
    # (cost $50). Production 9 business days, rush 5. FOB Houston, TX. 250 per carton, 33 lb.
    "stand": dict(
        date="November 12, 2026", out="Georgia-Power-Phone-Stand-Quote", ship_included=True,
        name="Clear Acrylic Phone Stand",
        summary="A sleek, one-piece clear acrylic stand that holds a phone upright on any desk, with your logo printed "
                "on the front.",
        details=[("Stand", 'Clear acrylic, 2.95" x 3.54" x 4.13", shaped from one solid piece'),
                 ("Logo", "Your logo in full color, printed on the front")],
        unit="stand", units="stands", sub=None,
        tiers=[(100, 3.25, 1.95), (300, 2.55, 1.53), (500, 2.00, 1.20), (800, 1.80, 1.08), (1000, 1.45, 0.87),
               (1500, 1.15, 0.69), (3000, 0.833, 0.50), (5000, 0.533, 0.32)],
        setup=(50.00, 50.00), quantities=[250, 1200, 2600, 5200], photos=[("34-stand-gapower", "")],
        carton=(250, 33.0, (24, 14, 18)), band=CROSS_BAND, show_breaks=False,
        terms=[("Production", "9 business days after art approval, plus transit"), ("Ships to", "Columbus, GA 31904"),
               ("Shipping", "Included in the price"), ("Ordering", "Any quantity from 100 stands up")]),
    "plaque": dict(
        client="Golden Hour Medical", logo="logo-autotq.png", logo_h="0.42in", tax=None,
        date="November 11, 2026", out="Golden-Hour-Medical-Desk-Plaque-Quote",
        name="Clear Acrylic Desk Plaque with Slotted Base",
        summary="A clear acrylic desk plaque printed in full color, standing in a clear slotted base: a keepsake for "
                "the first AutoTQ field use.",
        details=[("Size", '2" x 3" plaque, 1/4" thick clear acrylic, with a clear slotted base'),
                 ("Text", "First AutoTQ Field Use, October 16, 2026, Pediatric Patient, printed in white"),
                 ("Logo", "AutoTQ logo in its brand red, printed directly on the acrylic")],
        unit="plaque", units="plaques",
        sub=lambda q: "Requested quantity" if q == 25 else None,
        tiers=[(25, 6.80, 4.08), (50, 5.317, 3.19), (100, 4.867, 2.92), (250, 4.467, 2.68), (500, 4.30, 2.58)],
        setup=(75.00, 45.00), quantities=[25],
        photos=[("32-plaque-autotq-real", "")],
        carton=(50, 4.0, (12, 10, 6)), band=CROSS_BAND,
        terms_title="Details", compact=True, show_breaks=False,
        terms=[("Production", "7-10 business days after you approve the proof. Made in the USA (Monroe, WA)."),
               ("In hand by December 3", "Approve the proof by Thursday, November 12. The plaques ship by ground "
                "from Washington and arrive in Boca Raton by December 3."),
               ("Shipping", "Ground shipping estimate, confirmed on the final invoice."),
               ("Artwork", "The mockup uses the AutoTQ logo from your website. If you have a vector file (AI, EPS "
                "or PDF), send it over. We send a free digital proof before anything is printed."),
               ("Setup", "One-time $75 setup. No other art fees."),
               ("Larger sizes", '3" x 4", 4" x 5" and 5" x 7" are also available if you want more room for '
                "the logo and text.")],
        next="Approve this quote and the proof by Thursday, November 12, and we will place the order right away."),
    "sunshade": dict(
        client="Bullet USA", logo="logo-bullet-stacked.png", logo_bg="#FF3954", logo_h="0.8in", tax=None,
        date="November 9, 2026", out="Bullet-USA-Sunshade-Quote",
        name="Custom Full-Color Windshield Sunshade",
        summary="A windshield sunshade printed edge to edge with your full-color design, so the whole windshield "
                "becomes the ad.",
        details=[("Size", '59" x 27.5", fits most cars, SUVs and trucks'),
                 ("Print", "Full-color sublimation across the entire front, made to your artwork"),
                 ("Folds", "Twists down into a compact circle for storage")],
        unit="sunshade", units="sunshades",
        sub=lambda q: "Requested quantity" if q == 1500 else None,
        tiers=[(100, 3.567, 2.14), (500, 3.183, 1.91), (1000, 3.083, 1.85), (2000, 3.067, 1.84), (3000, 3.05, 1.83)],
        setup=(50.00, 50.00), quantities=[1000, 1500, 2000],
        photos=[("27-sunshade-chiquita", "")],
        carton=(150, 45.0, (20, 15, 10)), band=CROSS_BAND,
        terms_title="Your questions, answered", compact=True, show_breaks=False,
        terms=[("Can you make this style?",
                "Yes. Your full blue-and-yellow Chiquita design is printed edge to edge across the front. This is a "
                "lightweight reflective polyester shade that twists flat, not padded bubble foil. A bubble-foil "
                "version is available at a higher price."),
               ("1. Unit price for 1,500",
                "$3.083 each: $4,624.50, plus the $50 setup, for $4,674.50 before shipping."),
               ("2. Production lead time",
                "Standard: about 50 business days (about 10 weeks) after art approval, shipped by ocean. "
                "Rush: 15 business days (about 3 weeks), shipped by air. Rush adds cost, which the factory "
                "confirms before you commit."),
               ("3. Shipping to Miami, FL",
                "About $562.50 for 10 cartons (about 450 lb), confirmed on the final invoice. Rush air freight "
                "costs more."),
               ("4. Material",
                '190T UV-proof polyester with a silver-coated reflective back, built-in spring frame and elastic '
                'strap. 59" x 27.5", 0.33 lb, each in its own poly bag.'),
               ("5. Pre-production sample",
                "Available on request; the factory confirms its cost and timing. A free digital proof comes first, "
                "before anything is made."),
               ("6. Artwork and setup fees",
                "One-time $50 setup. No other art fees.")],
        next="Send us the final artwork and confirm the quantity, and we will send a digital proof for approval."),
    # Mid option: Promos Selection PSIS0063, CPN-562790132 (ESP+ 556032037, read Nov 10, 2026). Full-color digital
    # sublimation, 55 x 25 in print area; $50 imprint charge (cost $30). Price includes shipping to one mainland US address.
    # Production 7 business days, rush 5. FOB Culver City, CA. 100 per carton, 21.6 lb, 17.7 x 17.7 x 13.6 in.
    "sunshade_mid": dict(
        client="Bullet USA", logo="logo-bullet-stacked.png", logo_bg="#FF3954", logo_h="0.8in", tax=None,
        date="November 10, 2026", out="Bullet-USA-Sunshade-Quote-Mid", ship_included=True,
        name="Sublimated Full-Color Windshield Sunshade",
        summary="A silver-coated fabric sunshade with your full-color design sublimated across the front, packed in its "
                "own storage pouch.",
        details=[("Size", '57.1" x 27.6", fits most cars, SUVs and trucks'),
                 ("Print", 'Full-color sublimation, 55" x 25" print area, made to your artwork'),
                 ("Storage", "Folds into an included travel pouch")],
        unit="sunshade", units="sunshades",
        sub=lambda q: "Requested quantity" if q == 1500 else None,
        tiers=[(100, 8.727, 5.236), (200, 8.477, 5.086), (300, 8.232, 4.939), (500, 5.338, 3.203),
               (1000, 5.137, 3.082), (1500, 4.94, 2.964), (2000, 4.748, 2.849), (3000, 4.56, 2.736)],
        setup=(50.00, 30.00), quantities=[1000, 1500, 2000],
        photos=[("27-sunshade-chiquita", "")],
        carton=(100, 21.6, (17.7, 17.7, 13.6)), band=CROSS_BAND,
        terms_title="Your questions, answered", compact=True, show_breaks=False,
        terms=[("Can you make this style?",
                "Yes. Your full blue-and-yellow Chiquita design is sublimated across the front, with a black back. "
                "This is a silver-coated fabric shade with a storage pouch, not padded bubble foil."),
               ("1. Unit price for 1,500",
                "$4.94 each: $7,410.00, plus the $50 setup, for $7,460.00. Shipping is included."),
               ("2. Production lead time",
                "Standard: 7 business days after art approval. Rush: 5 business days. Rush pricing is confirmed "
                "before you commit."),
               ("3. Shipping to Miami, FL",
                "Included in the price, to one address in the mainland US."),
               ("4. Material",
                '170T high-density silver-coated fabric, black back, travel pouch. 57.1" x 27.6", 0.6 lb each.'),
               ("5. Pre-production sample",
                "Available on request; the factory confirms its cost and timing. A free digital proof comes first, "
                "before anything is made."),
               ("6. Artwork and setup fees",
                "One-time $50 setup. No other art fees.")],
        next="Send us the final artwork and confirm the quantity, and we will send a digital proof for approval."),
    # High option: Flyer Sourcing EYJH054, CPN-562287298 (ESP+ 555529203, read Nov 10, 2026). $50 setup (cost $35).
    # Production 5-7 business days, rush 1-3. 100 per case, 33 lb, 22 x 20 x 18 in; ship point not given, so the
    # cross-country band is used. ESP+ lists the imprint as silkscreen: confirm full-color full-front print at this price.
    "sunshade_high": dict(
        client="Bullet USA", logo="logo-bullet-stacked.png", logo_bg="#FF3954", logo_h="0.8in", tax=None,
        date="November 10, 2026", out="Bullet-USA-Sunshade-Quote-High",
        name="Full-Print Windshield Sunshade",
        summary="A windshield sunshade printed across the entire front with your design, with the fastest turnaround "
                "of any option.",
        details=[("Size", '51" x 28", fits most cars'),
                 ("Print", "Printed across the entire front, made to your artwork"),
                 ("Speed", "Made in 5-7 business days, rush in 1-3")],
        unit="sunshade", units="sunshades",
        sub=lambda q: "Requested quantity" if q == 1500 else None,
        tiers=[(200, 11.58, 6.948), (500, 9.15, 5.49), (1000, 8.51, 5.106), (5000, 7.60, 4.56), (10000, 6.56, 3.936)],
        setup=(50.00, 35.00), quantities=[1000, 1500, 2000],
        photos=[("27-sunshade-chiquita", "")],
        carton=(100, 33.0, (22, 20, 18)), band=CROSS_BAND,
        terms_title="Your questions, answered", compact=True, show_breaks=False,
        terms=[("Can you make this style?",
                "Yes. Your full blue-and-yellow Chiquita design is printed across the entire front. This is a "
                "lightweight polyester shade that folds flat, not padded bubble foil."),
               ("1. Unit price for 1,500",
                "$8.51 each: $12,765.00, plus the $50 setup, for $12,815.00 before shipping."),
               ("2. Production lead time",
                "Standard: 5-7 business days after art approval. Rush: 1-3 business days. Rush pricing is "
                "confirmed before you commit."),
               ("3. Shipping to Miami, FL",
                "About $996 for 15 cartons (about 495 lb), confirmed on the final invoice."),
               ("4. Material",
                'Polyester, 51" x 28", each in its own poly bag.'),
               ("5. Pre-production sample",
                "Available on request; the factory confirms its cost and timing. A free digital proof comes first, "
                "before anything is made."),
               ("6. Artwork and setup fees",
                "One-time $50 setup. No other art fees.")],
        next="Send us the final artwork and confirm the quantity, and we will send a digital proof for approval."),
}


def r2(v):
    return round(v + 1e-9, 2)


def at(tiers, q, k):
    return [t[k] for t in tiers if t[0] <= q][-1]


def freight(c, q):
    per_carton, lb, (L, W, H) = c["carton"]
    base, per_lb = c["band"]
    cartons = math.ceil(q / per_carton)
    billable = max(q / per_carton * lb, cartons * L * W * H / DIM_DIVISOR)
    return r2(max(MIN_SHIPMENT, cartons * base + billable * per_lb))


# ESP+ Shipping Estimator, FedEx Ground per carton to 31904 (read Nov 12, 2026); see freight_nov12.json.
FREIGHT_NOV12 = json.loads((b.HERE / "freight_nov12.json").read_text(encoding="utf-8"))


def esp_freight(key, q):
    """Today's ESP+ estimate: FedEx Ground rate per carton x number of cartons (ESP+ bills each carton at full weight)."""
    f = FREIGHT_NOV12[key]
    return r2(f["fedex"] * math.ceil(q / f["per"]))


def option(c, q):
    price, cost = at(c["tiers"], q, 1), at(c["tiers"], q, 2)
    merch = r2(q * price) + c["setup"][0]
    ship = (0.0 if c.get("ship_included") else c["ship_fixed"][q] if c.get("ship_fixed")
            else esp_freight(c["ship_key"], q) if c.get("ship_key") else freight(c, q))
    rate = c.get("tax", b.TAX_RATE)
    tax = r2(rate * (merch + ship)) if rate else 0.0
    return dict(q=q, each=price, merch=merch, ship=ship, tax=tax, grand=r2(merch + ship + tax),
                profit=r2(merch - (q * cost + c["setup"][1])))


def breaks(c):
    t = c["tiers"]
    parts = [f"{b.money(p)} for {lo:,}-{t[i + 1][0] - 1:,}" if i + 1 < len(t) else f"{b.money(p)} for {lo:,}+"
             for i, (lo, p, _) in enumerate(t)]
    return f"{parts[0].replace(' for', ' a ' + c['unit'] + ' for', 1)}, " + ", ".join(parts[1:])


CSS = b.CSS + """
.quote-head { margin-top: 12pt; }
.card.one { flex: 0 0 auto; padding-top: 14pt; border-bottom: 0; }
.card.one .gal { flex-basis: 3.1in; height: 2.55in; }
.card.one .gal.g1 { --w: 2.95in; --h: 2.4in; }
table.qt { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; margin-top: 4pt; }
table.qt th, table.qt td { text-align: right; padding: 5pt 8pt; white-space: nowrap; }
table.qt thead th { background: var(--accent); color: #fff; font-size: 7.6pt; font-weight: 600; letter-spacing: .03em;
                    text-transform: uppercase; }
table.qt tbody td { font-size: 10pt; border-bottom: .75pt solid var(--rule); }
table.qt tbody tr:nth-child(odd) td { background: var(--tint); }
table.qt th.l, table.qt td.l { text-align: left; }
table.qt td.q b { font-weight: 600; }
table.qt td.q span { display: block; font-size: 8pt; color: var(--mute); }
table.qt td.t { font-weight: 700; color: var(--accent); }
.terms { display: grid; grid-template-columns: 1fr 1fr; gap: 6pt 24pt; margin-top: 12pt; }
.terms div { font-size: 8.8pt; line-height: 1.42; }
.terms dt { font-size: 7pt; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; color: var(--mute); }
.terms dd { margin-top: 1pt; }
.terms-h { margin-top: 14pt; }
.terms-h + .terms { margin-top: 6pt; }
.compact .card.one { padding-top: 10pt; }
.compact .card.one .gal { flex-basis: 2.6in; height: 1.95in; }
.compact .card.one .gal.g1 { --w: 2.5in; --h: 1.85in; }
.compact .quote-head { margin-top: 8pt; }
.compact table.qt td, .compact table.qt th { padding-top: 3.5pt; padding-bottom: 3.5pt; }
.compact .terms-h { margin-top: 10pt; }
.compact .terms { gap: 5pt 22pt; }
.compact .terms div { font-size: 8.4pt; line-height: 1.36; }
.compact .terms div:first-child { grid-column: 1 / -1; }
.compact .next { padding-top: 8pt; }
.next { margin-top: auto; }
"""


def build(key):
    c = QUOTES[key]
    client = c.get("client", b.CLIENT)
    taxed = c.get("tax", b.TAX_RATE) is not None
    opts = [option(c, q) for q in c["quantities"]]
    lg = c.get("logo", True)
    if isinstance(lg, str):  # a logo file for this quote only
        lp = b.HERE / lg
        logo = f"data:image/png;base64,{base64.b64encode(lp.read_bytes()).decode()}"
    else:
        logo = b.logo_uri() if lg else None
    if logo and c.get("logo_bg"):  # a logo drawn for dark backgrounds sits on a dark badge
        brand = (f'<span style="display:inline-block;background:{c["logo_bg"]};padding:8pt 11pt;border-radius:5pt">'
                 f'<img class="logo" src="{logo}" alt="{b.e(client)}" style="height:{c.get('logo_h', '0.34in')};display:block"></span>')
    else:
        brand = f'<img class="logo" src="{logo}" alt="{b.e(client)}">' if logo else "<span></span>"

    def sub(q):
        text = c["sub"](q) if c["sub"] else None
        return f"<span>{b.e(text)}</span>" if text else ""

    rows = "".join(
        f'<tr><td class="l q"><b>{o["q"]:,} {c["units"]}</b>{sub(o["q"])}</td>'
        f'<td>{b.each(o["each"])}</td><td>{b.money(o["merch"])}</td><td>{"Included" if c.get("ship_included") else b.money(o["ship"])}</td>'
        + (f'<td>{b.money(o["tax"])}</td>' if taxed else "")
        + f'<td class="t">{b.money(o["grand"])}</td></tr>' for o in opts)
    tax_head = "<th>GA sales tax (9%)</th>" if taxed else ""
    tax_note = "" if taxed else " Prices do not include sales tax."
    details = "".join(f'<p class="colors"><span>{b.e(k)}</span>{b.e(v)}</p>' for k, v in c["details"])
    terms = "".join(f"<div><dt>{b.e(k)}</dt><dd>{b.e(v)}</dd></div>" for k, v in c["terms"])
    body = f"""
<div class="title">
  <div class="lead">
    {brand}
    <div class="doc">
      <h1>Quote</h1>
      <p class="sub">{b.e(c["name"])}</p>
    </div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{b.e(client)}</dd></div>
    <div><dt>Prepared by</dt><dd>{b.e(b.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{b.e(c["date"])}</dd></div>
    <div><dt>{"Quantity" if len(opts) == 1 else "Quantity options"}</dt><dd>{f"{opts[0]['q']:,} {c['units']}" if len(opts) == 1 else len(opts)}</dd></div>
  </dl>
</div>
<section class="card one">
  {b.gallery({"photos": c["photos"]})}
  <div class="info">
    <h2>{b.e(c["name"])}</h2>
    <p class="sum">{b.e(c["summary"])}</p>
    {details}
    {f'<p class="colors"><span>Price breaks</span>{b.e(breaks(c))}</p>' if c.get("show_breaks", True) else ""}
  </div>
</section>
<section class="quote-head">
  <h3>{"Pricing" if len(opts) == 1 else "Pricing by quantity"}</h3>
  <table class="qt">
    <thead><tr><th class="l">Quantity</th><th>Per {c["unit"]}</th><th>Merchandise</th><th>Est. shipping</th>
      {tax_head}<th>Estimated total</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <p class="note">{c.get("fees_note") or f'Merchandise includes the one-time {b.fee(c["setup"][0])} setup.'} {"Shipping is included." if c.get("ship_included") else "Shipping is a conservative estimate and will be confirmed on the final invoice."}{tax_note}</p>
</section>
{f'<h3 class="terms-h">{b.e(c["terms_title"])}</h3>' if c.get("terms_title") else ""}
<dl class="terms">{terms}</dl>
<section class="next">
  <h3>Next steps</h3>
  <p>{b.e(c.get("next", "Choose a quantity and we will confirm the artwork for your approval, then send the final invoice."))}</p>
</section>"""
    page = f'<div class="page first{" compact" if c.get("compact") else ""}"><main>{body}</main><footer><span></span><span>Page 1 of 1</span></footer></div>'
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{b.e(client)} Quote: {b.e(c["name"])}'
           f'</title><style>{CSS}</style></head><body>{page}</body></html>')
    out_html, out_pdf = b.HERE / f'{c["out"]}.html', b.HERE / f'{c["out"]}.pdf'
    out_html.write_text(doc, encoding="utf-8")
    out_pdf.unlink(missing_ok=True)
    # Chrome sometimes exits non-zero after writing the PDF (teardown watchdog), so check the file instead.
    subprocess.run([b.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", out_html.as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not out_pdf.exists() or out_pdf.stat().st_size < 10_000:
        raise SystemExit(f"Chrome did not write {out_pdf.name}")
    for o in opts:
        print(f'{o["q"]:>5} {c["units"]:6s} {b.each(o["each"])}/{c["unit"]}  merch {b.money(o["merch"])}  '
              f'ship {b.money(o["ship"])}  tax {b.money(o["tax"])}  total {b.money(o["grand"])}  '
              f'profit {b.money(o["profit"])} (60% {b.money(o["profit"] * 0.6)})')
    print(f"wrote {out_pdf.name}")


if __name__ == "__main__":
    for k in sys.argv[1:] or list(QUOTES):
        build(k)
