#!/usr/bin/env python3
"""Builds the Georgia Power pricing PDF from the ESP+ presentation "Ga power order".

Every product lists its photos as (file stem in ./photos, caption) pairs.
A product with one photo shows it large; with several, all of them show in
a two-column grid with their captions.
"""
import base64
import html
import mimetypes
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHOTOS = HERE / "photos"
OUT_HTML = HERE / "Georgia-Power-Pricing.html"
OUT_PDF = HERE / "Georgia-Power-Pricing.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CLIENT = "Georgia Power"
PREPARED_BY = "Ben Garcia"
DATE = "October 13, 2026"

# Sell prices exactly as stored in the ESP+ presentation (rounded to 2 decimals
# on output, matching the presentation's RoundPricesToTwoDecimal setting).
# grids: (row label, [(qty_from, qty_to or 0 for open-ended, price)])
# incl: per grid, (imprint method, one-time setup, run charge each) that the printed total includes.
# setup / run / note / imprint / ref: further ESP+ detail kept for reference (not printed).
# hide: price-break quantities left off the printed table.
PRODUCTS = [
    dict(name="Collapsible Insulated Can Cooler Sleeve", ref="CPN-510819151",
         hide=[2600],
         incl=[("4CP Transfer (full color)", 30, 0.95)],
         photos=[("01-can-cooler-white", "White"), ("01-can-cooler-black", "Black"), ("01-can-cooler-clingstones", "Clingstones")],
         summary="Insulating can cooler sleeve that collapsible; made of polyester foam.",
         grids=[("", [(200, 599, 0.86), (600, 1199, 0.83), (1200, 2599, 0.80), (2600, 0, 0.74)])],
         setup=[("4CP Transfer", 30), ("Spot Color Transfer", 60), ("Silkscreen", 60)],
         run=[("4CP Transfer", 0.95), ("Spot Color Transfer", 0.65), ("Additional color/location, pad or screen", 0.45)],
         colors=["White", "Black"],
         imprint='3"H x 3"W · Side, Opposite Side'),
    dict(name="Slim Cooler Pocket Can Coolie", ref="CPN-510819136",
         hide=[2500, 5000],
         incl=[("Silkscreen", 50, 0)],
         photos=[("02-slim-coolie-black", "")],
         summary="These 12 oz Ultra Slim beverage insulators / coolers fill TALL orders for a fun promotional product giveaway!",
         grids=[("", [(100, 299, 0.98), (300, 499, 0.62), (500, 999, 0.61), (1000, 2499, 0.60),
                      (2500, 4999, 0.598), (5000, 0, 0.487)])],
         setup=[("Silkscreen", 50)], run=[],
         colors=["Black"],
         imprint='2.45"W x 3.65"H'),
    dict(name="2L Waterproof Dry Bag", ref="CPN-510819054",
         hide=[500, 1000, 3000],
         incl=[("Silkscreen", 50, 0)],
         photos=[("03-dry-bag-black-white", "")],
         summary="Dry Bag for swimming, kayaking and beach trips",
         grids=[("", [(100, 299, 9.417), (300, 499, 9.117), (500, 999, 8.85), (1000, 2999, 8.60), (3000, 0, 8.383)])],
         setup=[("Silkscreen imprint charge", 50)], run=[],
         colors=["Black", "Black-Green", "Black-Orange", "White", "Purple", "Army Green"],
         imprint='2" x 2" · Front'),
    dict(name="Basic Manicure Set", ref="CPN-510819034",
         hide=[2500, 5000],
         incl=[("Pad print", 40, 0)],
         photos=[("04-manicure-set-all-colors", "All three colors"), ("04-manicure-set-clear", "Clear"), ("04-manicure-set-pink", "Pink"), ("04-manicure-set-blue", "Indigo")],
         summary="Basic Manicure Set",
         grids=[("", [(250, 499, 2.92), (500, 999, 2.54), (1000, 2499, 2.21), (2500, 4999, 1.92), (5000, 0, 1.87)])],
         setup=[("Pad Print", 40)], run=[],
         colors=["Clear", "Pink", "Indigo"],
         imprint='1 1/2"W x 1"H · Front'),
    dict(name="Deluxe First Aid Event Kit", ref="CPN-558607411",
         hide=[1000, 2500],
         incl=[("Screen print", 55, 0)],
         photos=[("05-first-aid-kit-red", "Red"), ("05-first-aid-kit-black", "Black")],
         summary="Deluxe mini first aid kit with clip has lip balm, ibuprofen, bandages, BZK towelettes, first aid cream, sanitizer and adhesive pad",
         grids=[("", [(100, 249, 4.65), (250, 499, 4.55), (500, 999, 4.45), (1000, 2499, 4.35), (2500, 0, 4.25)])],
         setup=[("Screen Printed", 55)], run=[],
         colors=["Red", "Black"],
         imprint='1 1/2"H x 3"W, 1 3/4"H x 3"W · Front, Back'),
    dict(name="Sound Zone TWS & ANC Earbuds Set", ref="CPN-510818975",
         hide=[100, 250],
         incl=[("Digibrite (full color)", 50, 0)],
         photos=[("06-earbuds-black", "")],
         summary="Noise cancelling and wireless Bluetooth earbuds.",
         grids=[("", [(10, 19, 46.89), (20, 49, 45.52), (50, 99, 44.19), (100, 249, 42.90), (250, 0, 41.65)])],
         setup=[("Silk Screen", 40), ("Digibrite", 50)], run=[],
         colors=["Black", "White/Blue", "White/Lime", "White/Red"],
         imprint='0.75"H x 0.75"W · Front'),
    dict(name="Boxed Cleaner Kit", ref="CPN-510818957",
         hide=[1000, 2500],
         incl=[("1-Color", 45, 0)],
         photos=[("07-cleaner-kit-all-colors", "")],
         summary="Cleaner kit with a 2 oz. spray cleaner, cleaning cloth and optional screwdriver keychain.",
         grids=[("1-Color", [(100, 249, 4.75), (250, 499, 4.57), (500, 999, 4.33), (1000, 2499, 3.93), (2500, 0, 3.76)])],
         setup=[("1-Color", 45), ("Full Color", 65), ('3.5" x 2" double-sided insert card', 25)], run=[],
         colors=["Navy Blue 288 U", "Cherry Red 199 U", "Black", "Stone Grey 420 U", "White"],
         imprint='2.25" x 2.25", 1.75" x 1.5" · Cloth, Bottle label'),
    dict(name="Stainless Steel Cup", ref="CPN-510818918",
         hide=[1000, 2500, 5000],
         incl=[("Silkscreen", 50, 0)],
         photos=[("08-cup-black", "Black"), ("08-cup-white", "White"), ("08-cup-lifestyle", "Both colors")],
         summary="This 304 stainless steel, portable water cup is easy to clean and dishwasher safe. Wide mouth cup is easy to drink and pour.",
         grids=[("", [(50, 99, 3.72), (100, 249, 3.38), (250, 499, 3.13), (500, 999, 2.98), (1000, 2499, 2.90),
                      (2500, 4999, 2.81), (5000, 0, 2.73)])],
         setup=[("Silkscreen", 50)], run=[],
         colors=["Black", "White"],
         imprint='1.57" x 0.78" · Front, Back'),
    dict(name="Caddy Golf Towel White with Black Stripes", ref="CPN-510818893",
         hide=[150],
         incl=[("Screen print", 50, 0)],
         photos=[("09-golf-towel", "")],
         summary='The Caddy Golf Towel is an extra-large 22" x 44" towel made from premium soft cotton, offering superior absorption.',
         grids=[("", [(50, 74, 20.99), (75, 149, 20.49), (150, 0, 19.99)])],
         setup=[("Screen Print", 50)], run=[],
         colors=["White-Black"],
         imprint='3" x 13"'),
    dict(name="Leatherman® Rev", ref="CPN-557079749",
         hide=[144],
         incl=[("Laser engraving", 70, 0)],
         photos=[("10-leatherman-closed", "Closed"), ("10-leatherman-open", "Open")],
         summary='Stainless steel multi-tool that measures 4" when closed and includes pliers, screwdrivers, wire cutters and more',
         grids=[("", [(24, 47, 66.50), (48, 143, 65.50), (144, 0, 62.95)])],
         setup=[("Laser Engraving", 70)], run=[],
         colors=["Silver"],
         imprint='3/8"H x 1 1/2"L, 5/16" x 1" · Back of handle, Main blade'),
    dict(name="3 LED Portable Mini Flashlight Key Chain", ref="CPN-561715023",
         hide=[3000, 8000, 12000],
         incl=[("", 0, 0)],
         photos=[("11-flashlight-silver", "Silver"), ("11-flashlight-red", "Red"), ("11-flashlight-blue", "Blue"), ("11-flashlight-black", "Black")],
         summary="3 LED portable mini flashlight key chain, energy-saving, durable, easy to carry.",
         grids=[("", [(100, 199, 2.58), (200, 399, 1.84), (400, 999, 1.58), (1000, 2999, 1.28), (3000, 7999, 1.21),
                      (8000, 11999, 1.10), (12000, 0, 0.88)])],
         setup=[], run=[], note="Pricing based on a 1-color, 1-side logo.",
         colors=["Silver", "Red", "Blue", "Black"],
         imprint='0.9" x 0.6"'),
    dict(name="Mobile Office Pencil Case", ref="CPN-510818744",
         incl=[("One-color print", 70, 0)],
         photos=[("12-pencil-case", ""), ("12-pencil-case-filled", "")],
         summary="Mobile pencil case with zippered main compartment, fully lined interior, front slash pocket, pull tabs and side snap for clipping.",
         grids=[("", [(65, 0, 7.12)])],
         setup=[("One Color", 70)], run=[],
         colors=["Black"],
         imprint='3.25"W x 1.5"H, 3"W x 1.5"H · Front pocket center'),
    dict(name='3"x 5" Waterproof Notebook Police Notepad', ref="CPN-510818710",
         hide=[1000],
         incl=[("", 0, 0)],
         photos=[("13-notepad-black-gray", "")],
         summary='Promotional Custom Logo Imprinted 3"x 5" Waterproof Notebook Police Notepad',
         grids=[("", [(300, 499, 2.11), (500, 999, 1.64), (1000, 0, 1.34)])],
         setup=[], run=[], note="Pricing based on one-color, one-location logo imprinting.",
         colors=["Black", "Gray"],
         imprint=""),
    dict(name="Magnetic Two-way Fast Charging Power Bank", ref="CPN-510818679",
         hide=[250, 500, 1000, 3000],
         incl=[("", 0, 0)],
         photos=[("14-power-bank", "")],
         summary="15W Fast Charging Magnetic Wireless Power Bank",
         grids=[("", [(100, 249, 33.95), (250, 499, 33.15), (500, 999, 32.333), (1000, 2999, 31.533), (3000, 0, 28.383)])],
         setup=[], run=[],
         colors=["Black"],
         imprint=""),
    dict(name="15 Oz. BruMate Muv Fashion Colors", ref="CPN-510818653",
         hide=[96, 288, 480],
         incl=[("Laser engrave", 45, 2.0)],
         photos=[("15-brumate-mug", "")],
         summary="15 oz, insulated travel mug made of stainless steel with spill-resistant lid.",
         grids=[("", [(24, 47, 52.91), (48, 95, 46.01), (96, 287, 40.01), (288, 479, 34.79), (480, 0, 30.25)])],
         setup=[("Laser Engrave / UV Print", 45), ("CB Drinkware Small", 95)],
         run=[("Laser Engrave / UV Print", 2.00)],
         colors=["Dune", "Guava", "Lilac Dusk", "Nightfall Blue", "Sage", "Lavender"],
         imprint='2.5"H x 2.5"W, 1.0"H x 2.5"W · Side 1 top, Side 1 bottom, Side 2 top'),
    dict(name="The Madelyn Cotton Canvas Tote Bag", ref="CPN-510818543",
         hide=[100, 250],
         incl=[("Transfer (full color)", 95, 0)],
         photos=[("16-tote-black", "Natural/Black"), ("16-tote-navy", "Natural/Navy"), ("16-tote-red", "Natural/Red")],
         summary='Boat tote bag made of cotton canvas with an open main compartment and 20" handles.',
         grids=[("", [(10, 19, 34.97), (20, 49, 30.41), (50, 99, 26.44), (100, 249, 22.99), (250, 0, 19.99)])],
         setup=[("Silk Screen", 45), ("Transfer", 95), ("Embroidery tape charge, new order", 100)],
         run=[("Embroidery metallic thread", 0.35)],
         colors=["Natural/Black", "Natural/Navy", "Natural/Red"],
         imprint='10.0"H x 4.0"W · Side 1'),
    # Added to the ESP+ presentation on Oct 13. The pen uses its imprinted price grid (ESP+ also holds an
    # unimprinted grid $0.20 lower); Laser Max (+$0.20 ea) and Color Jet (+$0.30 ea) are not included.
    dict(name="Tres-Chic w/ Stylus - Laser Engraved - Metal Pen", ref="CPN-558978248",
         hide=[2500, 5000],
         incl=[("Laser engraving", 0, 0)],
         photos=[("17-pen-all-colors", "All five colors"), ("17-pen-navy", "Navy Blue"), ("17-pen-bright-red", "Bright Red"),
                 ("17-pen-dark-red", "Dark Red"), ("17-pen-gunmetal", "Gunmetal"), ("17-pen-black", "Black")],
         summary='5.55" x 0.39" Tres-Chic metal pen with stylus point with laser engraved imprint.',
         grids=[("", [(100, 499, 0.98), (500, 999, 0.96), (1000, 2499, 0.94), (2500, 4999, 0.92), (5000, 0, 0.90)])],
         setup=[], run=[("Laser Max", 0.20), ("Color Jet", 0.30)], note="Pricing is for a laser-engraved imprint.",
         colors=["Navy Blue-Silver", "Bright Red-Silver", "Dark Red-Silver", "Gunmetal-Silver", "Black-Silver"],
         imprint='2"W x 0.295"H'),
    dict(name="Platinum Golf Kit", ref="CPN-559350442",
         hide=[150],
         incl=[("Full color", 80, 0)],
         photos=[("18-golf-kit", "")],
         summary="Platinum Plus Golf Kit with Pro V1 balls, divot tool, markers, brush and pouch, all with full color imprint.",
         grids=[("", [(25, 74, 56.99), (75, 149, 55.99), (150, 0, 54.99)])],
         setup=[("Full color", 80)], run=[],
         colors=["Assorted"],
         imprint='7/8" diameter on golf balls, ball markers and pouch; 5/8" x 1/2" on D-brush'),
]

MAX_COLORS = 12
PER_PAGE = 2


def e(s):
    return html.escape(str(s), quote=False)


def unit(v):
    # +1e-9 so stored values like 0.487 / 9.417 round the way ESP+ displays them
    return round(v + 1e-9, 2)


def money(v):
    return f"${unit(v):,.2f}"


def total(q, price, setup, run):
    """Order total at quantity q: the printed unit price plus any run charge, times q, plus setup."""
    return q * (unit(price) + run) + setup


def photo_uri(stem):
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = PHOTOS / f"{stem}.{ext}"
        if p.exists():
            mime = mimetypes.guess_type(p.name)[0] or "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
    raise FileNotFoundError(f"photo missing: {stem}")


def logo_uri():
    """The client logo, if a logo.png / .jpg / .svg / .webp file sits next to this script."""
    for ext in ("png", "jpg", "jpeg", "svg", "webp"):
        p = HERE / f"logo.{ext}"
        if p.exists():
            mime = "image/svg+xml" if ext == "svg" else (mimetypes.guess_type(p.name)[0] or "image/png")
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
    return None


def gallery(p):
    if not p["photos"]:
        return '<div class="gal one"><figure><div class="fr empty"></div></figure></div>'
    figs = ""
    for stem, cap in p["photos"]:
        caption = f"<figcaption>{e(cap)}</figcaption>" if cap else ""
        figs += f'<figure><div class="fr"><img src="{photo_uri(stem)}" alt=""></div>{caption}</figure>'
    n = len(p["photos"])
    return f'<div class="gal {"one" if n == 1 else "grid three" if n > 4 else "grid"}">{figs}</div>'


def qty_range(lo, hi):
    return f"{lo:,} up to {hi:,}" if hi else f"{lo:,} and up"


def price_table(p):
    """One row per price-break range: unit price, and the all-in total at the low end of the range."""
    grids, incl = p["grids"], p["incl"]
    group = ""
    if len(grids) > 1:
        group = '<tr class="grp"><th></th>' + "".join(f'<th colspan="2">{e(label)}</th>' for label, _ in grids) + "</tr>"
    head = '<tr><th class="q">Quantity</th>' + "<th>Each</th><th>Starting at</th>" * len(grids) + "</tr>"
    rows = ""
    for i, (lo, hi, _) in enumerate(grids[0][1]):
        if lo in p.get("hide", ()):
            continue
        cells = ""
        for (_, prices), (_, setup, run) in zip(grids, incl):
            price = prices[i][2]
            cells += f'<td>{money(unit(price) + run)}</td><td class="t">{money(total(lo, price, setup, run))}</td>'
        rows += f'<tr><td class="q">{qty_range(lo, hi)}</td>{cells}</tr>'
    return f'<table class="pt"><thead>{group}{head}</thead><tbody>{rows}</tbody></table>'


def setup_line(p):
    setup = sum(x[1] for x in p["incl"])
    return f'<p class="fee">Starting totals include a one-time {money(setup)} setup fee.</p>' if setup else ""


def detail(label, value):
    return f'<div class="row"><span class="k">{label}</span><span class="v">{value}</span></div>'


def card(n, p):
    colors = p["colors"]
    shown = ", ".join(colors[:MAX_COLORS])
    if len(colors) > MAX_COLORS:
        shown += f", +{len(colors) - MAX_COLORS} more"
    rows = detail("Colors", e(shown))
    summary = f'<p class="sum">{e(p["summary"])}</p>' if p["summary"] != p["name"] else '<p class="sum"></p>'
    return f"""
<section class="card">
  {gallery(p)}
  <div class="info">
    <div class="eyebrow"><span class="num">{n:02d}</span></div>
    <h2>{e(p["name"])}</h2>
    {summary}
    {price_table(p)}
    {setup_line(p)}
    <div class="rows">{rows}</div>
  </div>
</section>"""


def summary_rows():
    out = ""
    for i, p in enumerate(PRODUCTS, 1):
        lo, _, price = p["grids"][0][1][0]
        _, setup, run = p["incl"][0]
        out += (f'<tr><td class="n">{i:02d}</td><td class="nm">{e(p["name"])}</td>'
                f'<td class="q">{lo:,}</td>'
                f'<td class="pr">{money(total(lo, price, setup, run))}</td></tr>')
    return out


def page(body, num, total_pages, first=False):
    logo = logo_uri()
    mark = f'<img src="{logo}" alt="">' if logo else ""
    who = "Product Pricing" if logo else f"{e(CLIENT)} · Product Pricing"
    head = "" if first else (f'<header class="run"><span class="who">{mark}{who}</span>'
                             f'<span>{e(DATE)}</span></header>')
    return f"""
<div class="page{' first' if first else ''}">
  {head}
  <main>{body}</main>
  <footer><span></span><span>Page {num} of {total_pages}</span></footer>
</div>"""


CSS = """
@page { size: 8.5in 11in; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --ink:#18212c; --mute:#5d6978; --rule:#dde2e8; --tint:#f3f5f8; --accent:#1f3a5f; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Avenir Next", "Helvetica Neue", Helvetica, Arial, sans-serif; color: var(--ink);
       font-size: 9.4pt; line-height: 1.45; }
.page { width: 8.5in; height: 11in; padding: 0.5in 0.6in 0.42in; display: flex; flex-direction: column;
        page-break-after: always; overflow: hidden; }
.page:last-child { page-break-after: auto; }
main { flex: 1; display: flex; flex-direction: column; min-height: 0; }
header.run { display: flex; justify-content: space-between; font-size: 7.6pt; letter-spacing: .09em;
             text-transform: uppercase; color: var(--mute); padding-bottom: 9pt; align-items: center;
             border-bottom: 1.5pt solid var(--accent); margin-bottom: 4pt; }
footer { display: flex; justify-content: space-between; font-size: 7.4pt; color: var(--mute);
         border-top: .75pt solid var(--rule); padding-top: 7pt; }

/* cover / summary */
.title { border-top: 4pt solid var(--accent); padding-top: 20pt; margin-bottom: 22pt; }
.title .kicker { font-size: 8pt; letter-spacing: .16em; text-transform: uppercase; color: var(--accent);
                 font-weight: 600; }
.title h1 { font-size: 30pt; line-height: 1.1; font-weight: 600; letter-spacing: -.01em; margin: 6pt 0 14pt; }
.title .lead { display: flex; justify-content: space-between; align-items: center; gap: 24pt;
               margin: 4pt 0 20pt; }
.title .logo { height: 0.62in; width: auto; }
.title .doc { text-align: right; }
.title .doc h1 { font-size: 24pt; margin: 4pt 0 0; }
header.run .who { display: flex; align-items: center; gap: 12pt; }
header.run .who img { height: 15pt; width: auto; }
.meta { display: flex; gap: 34pt; }
.meta div { font-size: 9.4pt; }
.meta span { display: block; font-size: 7pt; letter-spacing: .12em; text-transform: uppercase;
             color: var(--mute); margin-bottom: 2pt; }
h3 { font-size: 8pt; letter-spacing: .14em; text-transform: uppercase; color: var(--accent);
     font-weight: 600; margin-bottom: 7pt; }
table.sumt { width: 100%; border-collapse: collapse; font-size: 9.4pt; }
table.sumt th { text-align: left; font-size: 7pt; letter-spacing: .1em; text-transform: uppercase;
                color: var(--mute); font-weight: 600; padding: 5pt 6pt; border-bottom: 1pt solid var(--ink); }
table.sumt td { padding: 6.6pt 6pt; border-bottom: .75pt solid var(--rule); }
table.sumt .n { color: var(--accent); font-weight: 600; width: 28pt; font-variant-numeric: tabular-nums; }
table.sumt .nm { font-weight: 500; }
table.sumt .rf { color: var(--mute); font-size: 8pt; white-space: nowrap; }
table.sumt .q, table.sumt .pr, table.sumt th.r { text-align: right; font-variant-numeric: tabular-nums;
                                                  white-space: nowrap; }
table.sumt .pr { font-weight: 600; }

/* product blocks: photos on the left, pricing on the right */
.card { flex: 1 1 auto; display: flex; gap: 0.32in; align-items: center; padding: 12pt 0;
        border-bottom: .75pt solid var(--rule); min-height: 0; }
.card:last-child { border-bottom: 0; }
.gal { flex: 0 0 3.4in; }
.gal figure { min-width: 0; }
.gal .fr { border: .75pt solid var(--rule); border-radius: 5pt; background: #fff; padding: 4pt;
           display: flex; align-items: center; justify-content: center; overflow: hidden; }
.gal img { max-width: 100%; max-height: 100%; object-fit: contain; display: block; }
.gal figcaption { font-size: 7.6pt; line-height: 1.2; text-align: center; color: var(--mute);
                  letter-spacing: .03em; margin-top: 3pt; }
.gal.one figure { width: 3.0in; margin: 0 auto; }
.gal.one img { max-height: 3.0in; }
.gal .fr.empty { height: 3.0in; background: var(--tint); }
.gal.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 7pt 8pt; }
.gal.grid .fr { aspect-ratio: 1; }
.gal.grid.three { grid-template-columns: 1fr 1fr 1fr; }
.gal.grid.three figure:last-child:nth-child(odd) { grid-column: auto; width: auto; }
.gal.grid figure:last-child:nth-child(odd) { grid-column: 1 / -1; width: calc(50% - 4pt); justify-self: center; }
.info { flex: 1; min-width: 0; }
.eyebrow { display: flex; align-items: baseline; gap: 8pt; margin-bottom: 3pt; }
.num { font-size: 8.4pt; font-weight: 700; color: var(--accent); letter-spacing: .06em; }
.ref { font-size: 7.6pt; color: var(--mute); letter-spacing: .06em; }
h2 { font-size: 15pt; line-height: 1.22; font-weight: 600; letter-spacing: -.005em; }
.sum { color: var(--mute); margin: 5pt 0 11pt; }
table.pt { width: 100%; border-collapse: collapse; margin-bottom: 11pt; font-variant-numeric: tabular-nums; }
table.pt th, table.pt td { text-align: right; padding: 4.2pt 8pt; white-space: nowrap; }
table.pt thead th { background: var(--accent); color: #fff; font-size: 7.2pt; font-weight: 600;
                    letter-spacing: .09em; text-transform: uppercase; padding: 5.5pt 8pt; }
table.pt thead .grp th { text-align: center; padding-bottom: 1pt; }
table.pt thead .grp + tr th { padding-top: 2pt; }
table.pt tbody td { font-size: 10pt; border-bottom: .75pt solid var(--rule); }
table.pt tbody tr:nth-child(odd) td { background: var(--tint); }
table.pt .q { text-align: left; }
table.pt td.q { font-weight: 500; }
table.pt td.t { font-weight: 700; }
.fee { font-size: 8.8pt; color: var(--mute); margin: -4pt 0 10pt; }
.row { display: flex; gap: 10pt; font-size: 9pt; line-height: 1.45; margin-top: 5pt; }
.row .k { flex: 0 0 48pt; font-size: 7pt; letter-spacing: .09em; text-transform: uppercase;
          color: var(--mute); padding-top: 1.6pt; white-space: nowrap; }
.row .v { flex: 1; }
.row b { font-weight: 600; }
"""


def build():
    chunks = [PRODUCTS[i:i + PER_PAGE] for i in range(0, len(PRODUCTS), PER_PAGE)]
    total_pages = 1 + len(chunks)
    cover = f"""
<div class="title">
  <div class="lead">
    {f'<img class="logo" src="{logo_uri()}" alt="{e(CLIENT)}">' if logo_uri() else f'<h1>{e(CLIENT)}</h1>'}
    <div class="doc">
      <h1>Product Pricing</h1>
    </div>
  </div>
  <div class="meta">
    <div><span>Prepared for</span>{e(CLIENT)}</div>
    <div><span>Prepared by</span>{e(PREPARED_BY)}</div>
    <div><span>Date</span>{e(DATE)}</div>
    <div><span>Items</span>{len(PRODUCTS)}</div>
  </div>
</div>
<h3>At a glance</h3>
<table class="sumt">
  <thead><tr><th>No.</th><th>Product</th><th class="r">Min. qty</th><th class="r">Starting at</th></tr></thead>
  <tbody>{summary_rows()}</tbody>
</table>"""
    pages = [page(cover, 1, total_pages, first=True)]
    n = 0
    for i, chunk in enumerate(chunks, 2):
        body = ""
        for p in chunk:
            n += 1
            body += card(n, p)
        pages.append(page(body, i, total_pages))
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
           f'<title>{e(CLIENT)} Product Pricing</title><style>{CSS}</style></head>'
           f'<body>{"".join(pages)}</body></html>')
    OUT_HTML.write_text(doc, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shown = sum(len(p["photos"]) for p in PRODUCTS)
    print(f"wrote {OUT_PDF.name}: {total_pages} pages, {len(PRODUCTS)} products, {shown} photos")


if __name__ == "__main__":
    sys.exit(build())
