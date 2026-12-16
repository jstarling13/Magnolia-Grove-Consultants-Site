"""Georgia Power order #50: two ways to bring the order to a $10,000 all-in budget.

Prices are the ESP+ prices on order #50 (Nov 24, 2026). Lower-quantity prices come from the same ESP+ price grids
used in the Nov 12 quotes. Shipping estimates come from the Nov 12 all-in quotes (conservative), scaled by
carton where the quantity changed. Georgia sales tax is 9% (Muscogee County, ZIP 31904) on merchandise plus shipping.
Writes Georgia-Power-Order-Options.html / .pdf. Same look as build_pricing.py (Oct 22 budget overview).
"""
import base64
import html
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_HTML = HERE / "Georgia-Power-Order-Options.html"
OUT_PDF = HERE / "Georgia-Power-Order-Options.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CLIENT = "Georgia Power"
PREPARED_BY = "Ben Garcia"
DATE = "November 30, 2026"
BUDGET = 10000
TAX = 0.09

# name, colors, {qty: price each} (only quantities with a known price), one-time fees, {qty: est. shipping}
ITEMS = [
    dict(n="Non-Woven Tote Bag", c="Royal Blue", p={1000: 1.292}, f=0, s={1000: 180.00}),
    dict(n="Multi-Function Pocket Knife", c="Blue", p={500: 1.50}, f=35, s={500: 45.00}),
    dict(n="The Rebel Inverted Umbrella", c="Cyan Blue, Red, Black", p={50: 20.75}, f=60, s={50: 87.74}),
    dict(n="Collapsible Can Cooler (foam)", c="Black background", p={100: 1.282, 250: 1.092, 500: 0.964, 650: 0.964},
         f=70, s={100: 42.39, 250: 42.39, 500: 42.39, 650: 84.78}),
    dict(n="Neoprene Slim Can Cooler", c="Black background", p={100: 2.578, 150: 2.578}, f=70, s={100: 42.39, 150: 42.39}),
    dict(n="3-LED Mini Flashlight", c="Silver, Red, Blue, Black", p={100: 2.58, 200: 1.84}, f=0, s={100: 66.42, 200: 66.42}),
    dict(n="Golf First Aid Kit", c="Black", p={250: 4.05}, f=0, s={250: 77.50}),
    dict(n="Clear Acrylic Phone Stand", c="Clear", p={250: 3.25}, f=50, s={250: 0.0}),
    dict(n="Stainless Steel Cup", c="White", p={50: 3.72, 100: 3.38}, f=50, s={50: 84.55, 100: 84.55}),
    dict(n="MopToppers Screen Cleaner Pen", c="Red, Royal Blue, Black", p={250: 2.59}, f=30, s={250: 48.18}),
    dict(n="Basic Manicure Set", c="Clear", p={250: 2.92}, f=40, s={250: 30.47}),
    dict(n="Tres-Chic Metal Stylus Pen", c="Dark Red, Navy, Black", p={100: 0.98, 250: 0.98}, f=0, s={100: 17.38, 250: 43.45}),
    dict(n="Titleist Pro V1 Golf Balls (dozens)", c="White", p={24: 68.43}, f=0, s={24: 47.06}),
    dict(n="Golf Ball, Poker Chip & Tee Set", c="Blue", p={72: 10.44, 150: 10.24}, f=50, s={72: 49.52, 150: 77.38}),
    dict(n="Leatherman® Rev", c="Silver", p={24: 66.50}, f=82.50, s={24: 27.99}),
    dict(n="15 oz BruMate Muv", c="Dune", p={50: 34.09}, f=0, s={50: 96.00}),
]
CURRENT = {i["n"]: max(i["p"]) if i["n"] != "3-LED Mini Flashlight" else 200 for i in ITEMS}
CURRENT.update({"Collapsible Can Cooler (foam)": 650, "Neoprene Slim Can Cooler": 150, "Tres-Chic Metal Stylus Pen": 250,
                "Golf Ball, Poker Chip & Tee Set": 150, "Stainless Steel Cup": 100})
# Option A: every giveaway stays, the four premium gifts come off, coolers trimmed.
OPTION_A = dict(CURRENT)
OPTION_A.update({"Collapsible Can Cooler (foam)": 500, "Neoprene Slim Can Cooler": 100,
                 "Titleist Pro V1 Golf Balls (dozens)": 0, "Golf Ball, Poker Chip & Tee Set": 0,
                 "Leatherman® Rev": 0, "15 oz BruMate Muv": 0})
# Option B: keep the golf gifts and the Leatherman, fewer giveaways.
OPTION_B = {n: 0 for n in CURRENT}
OPTION_B.update({"Non-Woven Tote Bag": 1000, "Multi-Function Pocket Knife": 500,
                 "Collapsible Can Cooler (foam)": 500, "Neoprene Slim Can Cooler": 100, "3-LED Mini Flashlight": 100,
                 "MopToppers Screen Cleaner Pen": 250, "Tres-Chic Metal Stylus Pen": 250,
                 "Titleist Pro V1 Golf Balls (dozens)": 24, "Golf Ball, Poker Chip & Tee Set": 72, "Leatherman® Rev": 24})
PLANS = [("Your list", CURRENT), ("Option A", OPTION_A), ("Option B", OPTION_B)]
BY = {i["n"]: i for i in ITEMS}


def e(s):
    return html.escape(str(s), quote=False)


def money(v):
    return f"${v:,.2f}"


def each(v):
    s = f"{v:,.3f}"
    return f"${s[:-1]}" if s.endswith("0") else f"${s}"


def r2(v):
    return round(v + 1e-9, 2)


def line(name, q):
    """(merchandise incl. one-time fees, est. shipping) for q pieces; (0, 0) when q is 0."""
    if not q:
        return 0.0, 0.0
    i = BY[name]
    if q not in i["p"]:
        raise SystemExit(f"no known price for {name} at {q}")
    return r2(q * i["p"][q] + i["f"]), i["s"][q]


def totals(plan):
    merch = r2(sum(line(n, q)[0] for n, q in plan.items()))
    ship = r2(sum(line(n, q)[1] for n, q in plan.items()))
    tax = r2(TAX * (merch + ship))
    return merch, ship, tax, r2(merch + ship + tax)


def all_in(name, q):
    m, s = line(name, q)
    return r2((m + s) * (1 + TAX))


def logo_uri():
    p = HERE / "logo.png"
    return f"data:image/png;base64,{base64.b64encode(p.read_bytes()).decode()}" if p.exists() else None


def plan_table(label, plan, note):
    rows, pieces = "", 0
    for n, q in plan.items():
        if not q:
            continue
        m, _ = line(n, q)
        pieces += q
        rows += (f'<tr><td class="nm">{e(n)}</td><td class="q">{q:,}</td>'
                 f'<td class="q">{each(BY[n]["p"][q])}</td><td class="pr">{money(m)}</td></tr>')
    merch, ship, tax, grand = totals(plan)
    count = sum(1 for q in plan.values() if q)
    rows += (f'<tr class="sum"><td class="nm">Merchandise ({count} items)</td><td class="q">{pieces:,}</td><td></td>'
             f'<td class="pr">{money(merch)}</td></tr>'
             f'<tr class="add"><td class="nm">Estimated shipping</td><td></td><td></td><td class="pr">{money(ship)}</td></tr>'
             f'<tr class="add"><td class="nm">Georgia sales tax (9%)</td><td></td><td></td><td class="pr">{money(tax)}</td></tr>'
             f'<tr class="grand"><td class="nm">Estimated total</td><td></td><td></td><td class="pr">{money(grand)}</td></tr>')
    return f"""
<div class="opt">
  <h4>{e(label)}</h4>
  <p class="why">{e(note)}</p>
  <table class="pkg">
    <thead><tr><th>Item</th><th class="r">Qty.</th><th class="r">Each</th><th class="r">Total</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</div>"""


def compare_table():
    head = "".join(f'<th class="r">{e(l)}</th>' for l, _ in PLANS)
    rows = ""
    for i, it in enumerate(ITEMS, 1):
        n = it["n"]
        cells = ""
        for _, plan in PLANS:
            q = plan[n]
            cells += f'<td class="q">{f"{q:,}" if q else "<span class=out>—</span>"}</td>'
        rows += (f'<tr><td class="n">{i:02d}</td><td class="nm">{e(n)}<span>{e(it["c"])}</span></td>'
                 f'<td class="q">{each(it["p"][CURRENT[n]])}</td><td class="q">{money(all_in(n, CURRENT[n]))}</td>{cells}</tr>')
    foot = "".join(f'<td class="q">{money(totals(p)[3])}</td>' for _, p in PLANS)
    rows += f'<tr class="tot"><td></td><td class="nm">Estimated total</td><td></td><td></td>{foot}</tr>'
    return (f'<table class="cmp"><thead><tr><th>No.</th><th>Item</th><th class="r">Each</th>'
            f'<th class="r">All-in at your qty.</th>{head}</tr></thead><tbody>{rows}</tbody></table>')


CSS = """
@page { size: 8.5in 11in; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --ink:#1b232e; --mute:#5f6b7a; --rule:#dde2e8; --tint:#f4f6f8; --accent:#1f3a5f; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Avenir Next", "Helvetica Neue", Helvetica, Arial, sans-serif; color: var(--ink);
       font-size: 9.4pt; line-height: 1.45; }
.page { width: 8.5in; height: 11in; padding: 0.5in 0.6in 0.42in; display: flex; flex-direction: column;
        page-break-after: always; overflow: hidden; }
.page:last-child { page-break-after: auto; }
main { flex: 1; display: flex; flex-direction: column; min-height: 0; }
header.run { display: flex; justify-content: space-between; align-items: center; font-size: 8pt;
             color: var(--mute); padding-bottom: 9pt; border-bottom: 1.5pt solid var(--accent); margin-bottom: 12pt; }
header.run .who { display: flex; align-items: center; gap: 12pt; }
header.run .who img { height: 15pt; width: auto; }
footer { display: flex; justify-content: space-between; font-size: 7.6pt; color: var(--mute);
         border-top: .75pt solid var(--rule); padding-top: 7pt; }
.meta dt, h3, h4, table th { font-size: 7pt; font-weight: 600; letter-spacing: .07em; text-transform: uppercase;
                             color: var(--mute); }
.title { border-top: 4pt solid var(--accent); padding-top: 9pt; }
.title .lead { display: flex; justify-content: space-between; align-items: center; gap: 24pt; }
.title .logo { height: 0.5in; width: auto; }
.title .doc { text-align: right; }
.title h1 { font-size: 22pt; line-height: 1.12; font-weight: 700; letter-spacing: -.012em; }
.title .sub { font-size: 10.5pt; color: var(--mute); margin-top: 3pt; }
.meta { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0 18pt; margin-top: 10pt;
        padding: 6pt 0; border-top: .75pt solid var(--rule); border-bottom: .75pt solid var(--rule); }
.meta dd { font-size: 9.4pt; margin-top: 1pt; }
h3 { color: var(--accent); margin-bottom: 5pt; }
.exec { margin-top: 12pt; }
.leadp { font-size: 9.2pt; line-height: 1.45; margin-bottom: 10pt; }
.opts { display: grid; grid-template-columns: 1fr 1fr; gap: 20pt; align-items: start; }
.opt h4 { color: var(--accent); font-size: 8pt; margin-bottom: 2pt; }
.opt .why { font-size: 8.4pt; color: var(--mute); line-height: 1.35; margin-bottom: 5pt; min-height: 23pt; }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
table th { text-align: left; padding: 2pt 5pt; border-bottom: 1pt solid var(--ink); }
table th.r { text-align: right; }
table.pkg { font-size: 8.4pt; }
table.pkg td { padding: 1.6pt 5pt; border-bottom: .75pt solid var(--rule); }
table.pkg tr.add td { border-bottom: 0; color: var(--mute); padding-top: 1pt; padding-bottom: 1pt; }
table.pkg tr.grand td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; color: var(--accent);
                        font-size: 9.4pt; }
table.pkg tr.sum td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; }
.q, .pr { text-align: right; white-space: nowrap; }
table.pkg .pr { font-weight: 600; }
.box { margin-top: 14pt; background: var(--tint); border-radius: 6pt; padding: 9pt 12pt; }
.box h3 { margin-bottom: 4pt; }
.box p { font-size: 8.6pt; line-height: 1.42; }
table.cmp { font-size: 8.4pt; }
table.cmp td { padding: 2.4pt 5pt; border-bottom: .75pt solid var(--rule); vertical-align: top; }
table.cmp .n { color: var(--accent); font-weight: 600; width: 20pt; }
table.cmp .nm { font-weight: 500; }
table.cmp .nm span { display: block; font-size: 7.4pt; color: var(--mute); font-weight: 400; }
table.cmp .out { color: #a9b2bd; }
table.cmp tr.tot td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; color: var(--accent);
                      font-size: 9pt; padding-top: 5pt; }
table.cmp th:nth-child(n+5), table.cmp td:nth-child(n+5) { background: #eef2f7; }
.notes { margin-top: 14pt; }
.notes li { font-size: 8.2pt; color: var(--mute); line-height: 1.4; margin: 0 0 3pt 12pt; }
.next { margin-top: auto; border-top: 1.5pt solid var(--accent); padding: 9pt 0 10pt; margin-bottom: 4pt; }
.next p { font-size: 9.4pt; line-height: 1.5; max-width: 6.4in; }
"""


def page(body, num, total, first=False):
    logo = logo_uri()
    mark = f'<img src="{logo}" alt="">' if logo else e(CLIENT)
    head = "" if first else (f'<header class="run"><span class="who">{mark}<span>Order Options</span></span>'
                             f'<span>{e(DATE)}</span></header>')
    return (f'<div class="page"><main>{head}{body}</main>'
            f'<footer><span></span><span>Page {num} of {total}</span></footer></div>')


def build():
    cur, a, b = (totals(p)[3] for _, p in PLANS)
    for label, p in PLANS[1:]:
        if totals(p)[3] > BUDGET:
            raise SystemExit(f"{label} is {money(totals(p)[3])}, over the ${BUDGET:,} budget")
    logo = logo_uri()
    brand = f'<img class="logo" src="{logo}" alt="{e(CLIENT)}">' if logo else f"<h1>{e(CLIENT)}</h1>"
    n_items = sum(1 for q in CURRENT.values() if q)
    cover = f"""
<div class="title">
  <div class="lead">
    {brand}
    <div class="doc"><h1>Promotional Merchandise</h1><p class="sub">Order Options for a $10,000 Budget</p></div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{e(CLIENT)}</dd></div>
    <div><dt>Prepared by</dt><dd>{e(PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{e(DATE)}</dd></div>
    <div><dt>Budget</dt><dd>${BUDGET:,} all-in</dd></div>
  </dl>
</div>
<section class="exec">
  <h3>Executive summary</h3>
  <p class="leadp">The full list of {n_items} items comes to an estimated <b>{money(cur)}</b> with logos, setup,
  shipping and Georgia sales tax. Below are two ways to bring it under $10,000. <b>Option A</b> keeps every giveaway
  and sets the premium gifts aside for now. <b>Option B</b> keeps the golf gifts and the Leatherman and trims the
  giveaways. Items can be swapped between the two; page 2 shows the all-in cost of every item.</p>
  <div class="opts">
    {plan_table(f"Option A · {money(a)}", OPTION_A,
                "Every giveaway on your list. Can coolers trimmed to 500 classic and 100 slim. Pro V1, golf sets, Leatherman and BruMate left off.")}
    {plan_table(f"Option B · {money(b)}", OPTION_B,
                "Pro V1, Leatherman and golf sets (at the 72-set minimum), plus the core giveaways. Umbrellas, first aid kits, phone stands, cups, manicure sets and BruMate left off.")}
  </div>
  <div class="box">
    <h3>Pricing basis</h3>
    <p>Every total includes your Georgia Power logo, the supplier's setup and proof fees, estimated ground shipping
    to Columbus, GA 31904 and 9% Georgia sales tax. Shipping is a conservative estimate and will be confirmed on the
    final invoice.</p>
  </div>
</section>"""
    detail = f"""
<h3>Every item, side by side</h3>
<p class="leadp">"All-in" is what each item adds to the total at the quantity on your list, including its setup,
shipping and tax. Use it to swap items in or out of either option.</p>
{compare_table()}
<ul class="notes">
  <li>Can coolers, flashlights, cups and golf sets drop in price per piece as quantity goes up, so trimming them
  saves less than the per-piece price suggests.</li>
  <li>Minimums: phone stands, MopToppers pens and manicure sets start at 250; golf sets at 72; Leatherman and
  Pro V1 at 24.</li>
  <li>BruMate in Dune is subject to supplier stock at the time of order.</li>
</ul>
<section class="next">
  <h3>Next steps</h3>
  <p>Tell us which option you prefer, or which items to swap, and we will update the order and send the final
  invoice for approval.</p>
</section>"""
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(CLIENT)} Order Options</title>'
           f'<style>{CSS}</style></head><body>{page(cover, 1, 2, True)}{page(detail, 2, 2)}</body></html>')
    OUT_HTML.write_text(doc, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for label, p in PLANS:
        m, s, t, g = totals(p)
        print(f"{label}: merch {money(m)} ship {money(s)} tax {money(t)} total {money(g)}")
    print(f"wrote {OUT_PDF.name}")


OUT1_HTML = HERE / "Georgia-Power-Order-Summary.html"
OUT1_PDF = HERE / "Georgia-Power-Order-Summary.pdf"
# Recommended (Nov 30): the client's favorites (Pro V1, golf sets, Leatherman, BruMate) stay at full quantity;
# the giveaways are cut instead.
RECOMMENDED = {n: 0 for n in CURRENT}
RECOMMENDED.update({"Titleist Pro V1 Golf Balls (dozens)": 24, "Golf Ball, Poker Chip & Tee Set": 150,
                    "Leatherman® Rev": 24, "15 oz BruMate Muv": 50,
                    "Multi-Function Pocket Knife": 500, "Collapsible Can Cooler (foam)": 500,
                    "3-LED Mini Flashlight": 200, "Tres-Chic Metal Stylus Pen": 250})

CSS1 = """
.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 14pt; margin: 14pt 0 12pt; }
.stat { border-radius: 6pt; padding: 10pt 14pt; background: var(--tint); }
.stat.rec { background: var(--accent); color: #fff; }
.stat .k { font-size: 7pt; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; opacity: .8; }
.stat .v { font-size: 24pt; font-weight: 700; letter-spacing: -.01em; line-height: 1.15; margin-top: 2pt; }
.stat .d { font-size: 8.4pt; opacity: .85; margin-top: 1pt; }
table.sb { font-size: 8.4pt; }
table.sb th.g { text-align: center; border-bottom: .75pt solid var(--rule); padding-bottom: 1pt; }
table.sb th.g.rc { color: var(--accent); }
table.sb td { padding: 2.1pt 6pt; border-bottom: .75pt solid var(--rule); }
table.sb .nm span { color: var(--mute); font-size: 7.4pt; margin-left: 5pt; }
table.sb td.rc { background: #e9eff6; }
table.sb th.rc { background: #e9eff6; }
table.sb .out { color: #a9b2bd; }
table.sb tr.first td { border-top: 1pt solid var(--ink); }
table.sb tr.add td { border-bottom: 0; color: var(--mute); padding-top: 1.4pt; padding-bottom: 1.4pt; }
table.sb tr.sum td { font-weight: 700; border-bottom: 0; }
table.sb tr.grand td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; font-size: 9.6pt;
                       color: var(--accent); padding-top: 4pt; }
.basis { margin-top: 10pt; font-size: 8pt; color: var(--mute); line-height: 1.4; }
"""


def one_page():
    rec, cur = totals(RECOMMENDED), totals(CURRENT)
    if rec[3] > BUDGET:
        raise SystemExit(f"recommended total {money(rec[3])} is over budget")
    logo = logo_uri()
    brand = f'<img class="logo" src="{logo}" alt="{e(CLIENT)}">' if logo else f"<h1>{e(CLIENT)}</h1>"
    dash = '<span class="out">—</span>'
    rows = ""
    for it in ITEMS:
        n = it["n"]
        rq, cq = RECOMMENDED[n], CURRENT[n]
        rm, cm = line(n, rq)[0], line(n, cq)[0]
        rows += (f'<tr><td class="nm">{e(n)}<span>{e(it["c"])}</span></td>'
                 f'<td class="q rc">{f"{rq:,}" if rq else dash}</td><td class="q rc">{money(rm) if rq else dash}</td>'
                 f'<td class="q">{cq:,}</td><td class="q">{money(cm)}</td></tr>')
    rc_n = sum(1 for q in RECOMMENDED.values() if q)
    cur_n = sum(1 for q in CURRENT.values() if q)
    labels = [(f"Merchandise, incl. setup ({rc_n} / {cur_n} items)", 0, "sum first"),
              ("Estimated shipping", 1, "add"), ("Georgia sales tax (9%)", 2, "add"), ("Estimated total", 3, "grand")]
    for lab, k, cls in labels:
        rows += (f'<tr class="{cls}"><td class="nm">{e(lab)}</td><td class="rc"></td><td class="q rc">{money(rec[k])}</td>'
                 f'<td></td><td class="q">{money(cur[k])}</td></tr>')
    table = (f'<table class="sb"><thead><tr><th></th><th colspan="2" class="g rc">Recommended</th>'
             f'<th colspan="2" class="g">Current list</th></tr>'
             f'<tr><th>Item</th><th class="r rc">Qty.</th><th class="r rc">Total</th><th class="r">Qty.</th>'
             f'<th class="r">Total</th></tr></thead><tbody>{rows}</tbody></table>')
    body = f"""
<div class="title">
  <div class="lead">
    {brand}
    <div class="doc"><h1>Promotional Merchandise</h1><p class="sub">Recommended Order vs. Current List</p></div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{e(CLIENT)}</dd></div>
    <div><dt>Prepared by</dt><dd>{e(PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{e(DATE)}</dd></div>
    <div><dt>Budget</dt><dd>${BUDGET:,} all-in</dd></div>
  </dl>
</div>
<div class="stats">
  <div class="stat rec"><div class="k">Estimated recommended total</div><div class="v">{money(rec[3])}</div>
    <div class="d">{rc_n} items, under the ${BUDGET:,} budget</div></div>
  <div class="stat"><div class="k">Current total</div><div class="v">{money(cur[3])}</div>
    <div class="d">{cur_n} items, {money(cur[3] - BUDGET)} over budget</div></div>
</div>
<p class="leadp">The recommended order keeps all of your favorites at full quantity: the Titleist Pro V1s, golf
ball and tee sets, Leathermans and BruMate mugs. To stay under budget, the giveaways are narrowed to pocket knives,
classic can coolers (500), flashlights and Tres-Chic pens, saving {money(cur[3] - rec[3])}.</p>
{table}
<p class="basis">Both totals include your Georgia Power logo, the supplier's setup and proof fees, estimated ground
shipping to Columbus, GA 31904 and 9% Georgia sales tax. Shipping is a conservative estimate and will be confirmed on
the final invoice. Let us know if you would like to swap any items and we will update the order.</p>"""
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(CLIENT)} Order Summary</title>'
           f'<style>{CSS}{CSS1}</style></head><body>'
           f'<div class="page"><main>{body}</main></div></body></html>')
    OUT1_HTML.write_text(doc, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT1_PDF}", OUT1_HTML.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"recommended {money(rec[3])}, current {money(cur[3])}; wrote {OUT1_PDF.name}")


if __name__ == "__main__":
    sys.exit(one_page() if "--one-page" in sys.argv else build())
