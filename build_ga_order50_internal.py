"""Georgia Power order #50, complete order: what we charge for every line, our cost and our profit.
Internal (for Ben). Prices and costs are the ESP+ order #50 lines (Nov 24) and the presentation price/cost data
(price_cost.py). Shipping estimates as in build_ga_order50_options.py; shipping and tax are pass-through.
Writes Georgia-Power-Order-50-Internal.html / .pdf (one landscape page).
"""
import base64
import html
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_HTML = HERE / "Georgia-Power-Order-50-Internal.html"
OUT_PDF = HERE / "Georgia-Power-Order-50-Internal.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DATE = "December 2, 2026"
TAX = 0.09

# item, supplier, product #, qty, colors, price each, cost each, [(charge, price, cost)], est. shipping
L = [
    ("Non-Woven Tote Bag", "Luxes Promo", "SL0181", 1000, "Royal Blue", 1.292, 0.775, [], 180.00),
    ("Multi-Function Pocket Knife", "Brilliant Promo Gifts", "ZWD004-155", 500, "Blue", 1.50, 0.90, [("Setup", 35, 35)], 45.00),
    ("The Rebel Inverted Umbrella", "I Promotion Pro", "IPBX160A", 50, "17 Cyan, 17 Red, 16 Black", 20.75, 12.45, [("Setup", 60, 60)], 87.74),
    ("Titleist Pro V1 (dozens)", "Pro Golf Premiums", "T2029A", 24, "White", 68.43, 47.901, [], 47.06),
    ("Collapsible Can Cooler (foam)", "WBPromotion", "KZ98409-FullM", 650, "Black background", 0.964, 0.482,
     [("Setup", 50, 25), ("Proof", 20, 10)], 84.78),
    ("Neoprene Slim Can Cooler", "WBPromotion", "KZ98409-FullM", 150, "Black background", 2.578, 1.289,
     [("Setup", 50, 25), ("Proof", 20, 10)], 42.39),
    ("3-LED Mini Flashlight", "Anytime Promo", "ATTZ3681", 200, "50 each Silver, Red, Blue, Black", 1.84, 1.104, [], 66.42),
    ("15 oz BruMate Muv", "imprintID", "BRM7615", 50, "Dune", 34.09, 23.863, [], 96.00),
    ("Golf First Aid Kit", "Evans Mfg", "3988-EV", 250, "Black", 4.05, 2.43, [], 77.50),
    ("Clear Acrylic Phone Stand", "VIP Logo", "VPJHNX065", 250, "Clear", 3.25, 1.95, [("Setup", 50, 50)], 0.0),
    ("Stainless Steel Cup", "Lifeel (imprint by VIP Logo)", "YP031", 100, "White", 3.38, 2.028, [("Setup", 50, 50)], 84.55),
    ("MopToppers Screen Cleaner Pen", "Prime Line", "PL-1785", 250, "84 Red, 83 Royal, 83 Black", 2.59, 1.554, [("Setup", 30, 24)], 48.18),
    ("Golf Ball, Poker Chip & Tee Set", "imprintID", "GTGS042", 150, "Blue", 10.24, 6.144, [("Setup", 50, 40)], 77.38),
    ("Basic Manicure Set", "Promoful", "AA-FE77", 250, "Clear", 2.92, 1.752, [("Setup", 40, 32)], 30.47),
    ("Tres-Chic Metal Stylus Pen", "Goldstar", "LWJ", 250, "84 Red, 83 Navy, 83 Black", 0.98, 0.588, [], 43.45),
    ("Leatherman® Rev", "Compass Industries", "LM50", 24, "Silver", 66.50, 43.225,
     [("Setup", 70, 56), ("Paper proof", 12.50, 12.50)], 27.99),
]
# Color splits by product #: ESP+ prices and costs each color row separately, rounded to the cent.
SPLITS = {"IPBX160A": [16, 17, 17], "ATTZ3681": [50, 50, 50, 50], "PL-1785": [83, 84, 83], "LWJ": [83, 84, 83]}
# Fees we quoted that ESP+ does not list on the order (to confirm with the supplier).
QUOTE_ONLY = set()  # all setup/proof fees are now in ESP+ (Dec 2)
# ESP+ order #50 as read Nov 24: customer price per line incl. the decoration charges added in ESP+, and the
# product cost per line (net cost x qty). The build stops if any line disagrees.
ESP_PRICE = {"SL0181": 1292.00, "ZWD004-155": 785.00, "IPBX160A": 1097.50, "T2029A": 1642.32, "KZ98409-FullM": 1153.30,
             "ATTZ3681": 368.00, "BRM7615": 1704.50, "3988-EV": 1012.50, "VPJHNX065": 862.50, "YP031": 388.00,
             "PL-1785": 677.50, "GTGS042": 1586.00, "AA-FE77": 770.00, "LWJ": 245.00, "LM50": 1678.50}
ESP_COST = {"SL0181": 775.00, "IPBX160A": 622.50, "T2029A": 1149.62, "KZ98409-FullM": 506.65, "BRM7615": 1193.15,
            "3988-EV": 607.50, "VPJHNX065": 487.50, "YP031": 202.80, "PL-1785": 388.50, "GTGS042": 921.60,
            "AA-FE77": 438.00, "LWJ": 147.00}
ESP_PRODUCTS_TOTAL = 15262.62  # ESP+ order #50 Products (14,725.12 merchandise + 537.50 decoration charges), Dec 2
ESP_MARGIN = 5685.10  # ESP+ order #50 Margin, Dec 2


def r2(v):
    return round(v + 1e-9, 2)


def money(v):
    return f"${v:,.2f}"


def each(v):
    s = f"{v:,.3f}"
    return f"${s[:-1]}" if s.endswith("0") else f"${s}"


def e(s):
    return html.escape(str(s), quote=False)


rows, T = "", dict(units=0, merch=0.0, fees=0.0, charge=0.0, cost=0.0, ship=0.0)
chk_price, chk_cost, esp_products = {}, {}, 0.0
for i, (n, sup, pn, q, col, p, c, fees, ship) in enumerate(L, 1):
    parts = SPLITS.get(pn, [q])
    assert sum(parts) == q, (pn, parts, q)
    merch = r2(sum(r2(x * p) for x in parts))
    merch_cost = r2(q * c)  # ESP+ line Total Cost = qty x unit cost
    fee_p = sum(f[1] for f in fees)
    fee_c = sum(f[2] for f in fees)
    esp_fee = sum(f[1] for f in fees if (pn, f[0]) not in QUOTE_ONLY)
    chk_price[pn] = r2(chk_price.get(pn, 0) + merch + esp_fee)
    chk_cost[pn] = r2(chk_cost.get(pn, 0) + merch_cost)
    esp_products += merch + esp_fee
    charge = r2(merch + fee_p)
    cost = r2(merch_cost + fee_c)
    profit = r2(charge - cost)
    fee_txt = ", ".join(f"{f[0]} ${f[1]:,.2f}".replace(".00", "") + ("*" if (pn, f[0]) in QUOTE_ONLY else "")
                        for f in fees) or "—"
    rows += (f'<tr><td class="n">{i:02d}</td><td class="nm">{e(n)}<span>{e(pn)} · {e(sup)} · {e(col)}</span></td>'
             f'<td class="q">{q:,}</td><td class="q">{each(p)}</td><td class="q m">{each(c)}</td>'
             f'<td class="q">{money(merch)}</td>'
             f'<td class="q fee">{e(fee_txt)}</td><td class="q b">{money(charge)}</td>'
             f'<td class="q m">{money(cost)}</td><td class="q g">{money(profit)}</td>'
             f'<td class="q m">{profit / charge:.0%}</td></tr>')
    T["units"] += q
    T["merch"] += merch
    T["fees"] += fee_p
    T["charge"] += charge
    T["cost"] += cost
    T["ship"] += ship
bad = [(k, v, ESP_PRICE[k]) for k, v in chk_price.items() if abs(v - ESP_PRICE[k]) > 0.005]
bad += [(k, chk_cost[k], v) for k, v in ESP_COST.items() if abs(chk_cost[k] - v) > 0.005]
if bad or set(chk_price) != set(ESP_PRICE) or abs(r2(esp_products) - ESP_PRODUCTS_TOTAL) > 0.005:
    raise SystemExit(f"does not match ESP+ order #50: {bad} products {r2(esp_products)}")
T = {k: (v if k == "units" else r2(v)) for k, v in T.items()}
profit = r2(T["charge"] - T["cost"])
if abs(profit - ESP_MARGIN) > 0.005:
    raise SystemExit(f"profit {profit} does not match ESP+ margin {ESP_MARGIN}")
tax = r2(TAX * (T["charge"] + T["ship"]))
grand = r2(T["charge"] + T["ship"] + tax)
rows += (f'<tr class="sum"><td></td><td class="nm">Merchandise and setup ({len(L)} lines)</td><td class="q">{T["units"]:,}</td>'
         f'<td></td><td></td><td class="q">{money(T["merch"])}</td><td class="q">{money(T["fees"])}</td>'
         f'<td class="q">{money(T["charge"])}</td><td class="q">{money(T["cost"])}</td><td class="q g">{money(profit)}</td>'
         f'<td class="q">{profit / T["charge"]:.0%}</td></tr>'
         f'<tr class="add"><td></td><td class="nm">Estimated shipping (billed at cost)</td><td colspan="5"></td>'
         f'<td class="q">{money(T["ship"])}</td><td class="q">{money(T["ship"])}</td><td class="q">$0.00</td><td></td></tr>'
         f'<tr class="add"><td></td><td class="nm">Georgia sales tax, 9% (collected, passed through)</td><td colspan="5"></td>'
         f'<td class="q">{money(tax)}</td><td class="q">{money(tax)}</td><td class="q">$0.00</td><td></td></tr>'
         f'<tr class="grand"><td></td><td class="nm">Total to Georgia Power</td><td colspan="5"></td>'
         f'<td class="q">{money(grand)}</td><td class="q">{money(r2(T["cost"] + T["ship"] + tax))}</td>'
         f'<td class="q">{money(profit)}</td><td></td></tr>')

logo = HERE / "logo.png"
logo_img = (f'<img class="logo" src="data:image/png;base64,{base64.b64encode(logo.read_bytes()).decode()}" alt="Georgia Power">'
            if logo.exists() else "<b>Georgia Power</b>")

CSS = """
@page { size: 11in 8.5in; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --ink:#1b232e; --mute:#5f6b7a; --rule:#dde2e8; --tint:#f4f6f8; --accent:#1f3a5f; --good:#1d6b3a; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Avenir Next", "Helvetica Neue", Helvetica, Arial, sans-serif; color: var(--ink); font-size: 8pt; }
.page { width: 11in; height: 8.5in; padding: 0.32in 0.4in 0.28in; display: flex; flex-direction: column; overflow: hidden; }
.top { display: flex; justify-content: space-between; align-items: center; border-top: 4pt solid var(--accent); padding-top: 8pt; }
.logo { height: 0.42in; }
.top .doc { text-align: right; }
.top h1 { font-size: 18pt; font-weight: 700; letter-spacing: -.01em; line-height: 1.1; }
.top .sub { font-size: 9pt; color: var(--mute); margin-top: 2pt; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10pt; margin: 8pt 0 7pt; }
.stat { background: var(--tint); border-radius: 6pt; padding: 7pt 11pt; }
.stat.hi { background: var(--accent); color: #fff; }
.stat.pf { background: #e3f1e8; }
.stat .k { font-size: 6.8pt; font-weight: 600; letter-spacing: .07em; text-transform: uppercase; opacity: .8; }
.stat .v { font-size: 15pt; font-weight: 700; line-height: 1.2; }
.stat.pf .v { color: var(--good); }
.stat .d { font-size: 7.6pt; opacity: .85; }
table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
th { font-size: 6.6pt; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; color: var(--mute);
     text-align: right; padding: 2pt 4pt; border-bottom: 1pt solid var(--ink); vertical-align: bottom; }
th.l { text-align: left; }
td { padding: 1.3pt 4pt; border-bottom: .75pt solid var(--rule); vertical-align: top; }
td.n { color: var(--accent); font-weight: 600; width: 16pt; }
td.nm { font-weight: 500; }
td.nm span { font-size: 6.2pt; color: var(--mute); font-weight: 400; margin-left: 5pt; }
td.q { text-align: right; white-space: nowrap; }
td.fee { font-size: 6.8pt; color: var(--mute); white-space: normal; width: 1.05in; }
td.b { font-weight: 700; }
td.m { color: var(--mute); }
td.g { color: var(--good); font-weight: 600; }
tr.sum td { border-top: 1pt solid var(--ink); font-weight: 700; border-bottom: 0; padding-top: 3pt; }
tr.add td { border-bottom: 0; color: var(--mute); padding-top: 1pt; padding-bottom: 1pt; }
tr.grand td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; font-size: 9.6pt; color: var(--accent); padding-top: 4pt; }
.notes { margin-top: 8pt; display: grid; grid-template-columns: 1fr 1fr; gap: 2pt 20pt; }
.notes p { font-size: 7.4pt; color: var(--mute); line-height: 1.35; }
.notes b { color: var(--ink); }
"""

body = f"""
<div class="top">
  {logo_img}
  <div class="doc"><h1>Georgia Power · Complete Order</h1>
  <p class="sub">ESP+ order #50 · what we're charging, our cost and profit · Internal · {DATE}</p></div>
</div>
<div class="stats">
  <div class="stat hi"><div class="k">Total to Georgia Power</div><div class="v">{money(grand)}</div>
    <div class="d">incl. est. shipping and 9% tax</div></div>
  <div class="stat"><div class="k">Merchandise and setup</div><div class="v">{money(T["charge"])}</div>
    <div class="d">{len(L)} lines, {T["units"]:,} pieces</div></div>
  <div class="stat"><div class="k">Our cost (suppliers)</div><div class="v">{money(T["cost"])}</div>
    <div class="d">merchandise and setup</div></div>
  <div class="stat pf"><div class="k">Gross profit</div><div class="v">{money(profit)}</div>
    <div class="d">{profit / T["charge"]:.0%} margin on merchandise and setup</div></div>
</div>
<table>
  <thead><tr><th class="l">No.</th><th class="l">Item</th><th>Qty.</th><th>Price each</th><th>Our unit cost</th><th>Merchandise</th>
  <th>Setup / proof</th><th>We charge</th><th>Our cost</th><th>Profit</th><th>Margin</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
<div class="notes">
  <p><b>Prices and unit costs</b> are the ESP+ price and supplier net cost on order #50, checked line by line on Dec 2.
  Every line, all 14 POs and the totals tie to ESP+ (products $15,262.62, margin $5,685.10). ESP+ sales tax is set to
  9% on every line. Nothing has been sent to suppliers yet (14 draft POs).</p>
  <p><b>Shipping</b> is a conservative estimate from the Nov 12 quotes (tote, knife and BruMate estimated) and is
  billed at cost. Phone stand price includes shipping. The cup's imprint is done by VIP Logo ($50 at cost).</p>
  <p><b>Stock (Dec 2):</b> All items are active and orderable in ESP+. Live counts: first aid kits 5,986 Black;
  manicure sets 12,025; Tres-Chic pens Red 6,303, Navy 8,418, Black 70 now plus 5,000 arriving at Goldstar's
  Tennessee warehouse Dec 3. The other suppliers don't publish counts.</p>
  <p><b>To confirm:</b> ship-to address; Rebel item # (supplier site says IPBX160W). <b>Not included:</b> 100 tape
  measures (on hold, Gold Bond minimum is 250). MopToppers are a 1-color print at $2.59 (the Nov 12 quote's $3.59 was
  for the 5-color logo).</p>
</div>"""

doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Georgia Power Complete Order (Internal)</title>'
       f'<style>{CSS}</style></head><body><div class="page">{body}</div></body></html>')
OUT_HTML.write_text(doc, encoding="utf-8")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}",
                OUT_HTML.as_uri()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"charge {money(T['charge'])} cost {money(T['cost'])} profit {money(profit)} ship {money(T['ship'])} "
      f"tax {money(tax)} total {money(grand)}")
