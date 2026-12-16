#!/usr/bin/env python3
"""One-page quote for Titleist Pro V1 golf balls, in the same format as the Georgia Power proposal (build_pricing.py).

Prices from ESP+ (Ball Pro FGB0083, CPN-207051660, read Oct 29, 2026): priced per dozen (one box of 12 balls),
12+ $71.00, 24+ $70.29, 48+ $68.86; base price includes a full-color (1-4 color pad print) logo in one location;
$50 setup per order. Ships from Fairhaven, MA 02719; production 14 business days after PO, art and credit approval.

Shipping is the deal tracker's band model (build_tracker.py) at the Expected level: Fairhaven, MA to Columbus, GA
(about 1,050 miles, "Long" band: $16 per carton + $0.65 per billable lb). Carton contents are an estimate (ESP+ lists
only the box: 7.5 x 5.25 x 1.75 in, 24 oz), so the shipping figures are estimates. Georgia sales tax 9% (ZIP 31904,
freight taxable), the same rules as the proposal.

    python3 build_quote_prov1.py      -> Georgia-Power-Pro-V1-Quote.html / .pdf
"""
import math
import subprocess
import sys

import build_pricing as b

DATE = "October 29, 2026"
OUT_HTML = b.HERE / "Georgia-Power-Pro-V1-Quote.html"
OUT_PDF = b.HERE / "Georgia-Power-Pro-V1-Quote.pdf"

NAME = "Titleist Pro V1 Golf Balls"
SUMMARY = ("The #1 ball in golf: Titleist Pro V1, 12 white balls per box, each ball printed with your "
           "full-color logo.")
TIERS = [(12, 71.00, 49.70), (24, 70.29, 49.203), (48, 68.86, 48.202)]   # (min dozens, price, our cost) per dozen
SETUP = 50.00                                                             # per order (cost $40)
QUANTITIES = [12, 24, 48]                                                 # boxes (dozens): the ESP+ price breaks
PHOTOS = [("25-prov1", "")]   # ESP+ product photo (image 331256565); swap in a logo mockup when one is made

# Shipping estimate: tracker band model, Expected level
BOXES_PER_CARTON, CARTON_LB, CARTON_DIMS = 24, 37.0, (16, 12, 9)   # estimate: 24 boxes x 1.5 lb + packing
BASE_PER_CARTON, PER_LB, MIN_SHIPMENT, DIM_DIVISOR = 16.00, 0.65, 15.00, 139
TAX_RATE = b.TAX_RATE


def r2(v):
    return round(v + 1e-9, 2)


def price_at(q):
    return [p for lo, p, _ in TIERS if lo <= q][-1]


def cost_at(q):
    return [c for lo, _, c in TIERS if lo <= q][-1]


def freight(q):
    cartons = math.ceil(q / BOXES_PER_CARTON)
    L, W, H = CARTON_DIMS
    billable = max(q / BOXES_PER_CARTON * CARTON_LB, cartons * L * W * H / DIM_DIVISOR)
    return r2(max(MIN_SHIPMENT, cartons * BASE_PER_CARTON + billable * PER_LB))


def option(q):
    merch = r2(q * price_at(q)) + SETUP
    ship = freight(q)
    tax = r2(TAX_RATE * (merch + ship))
    grand = r2(merch + ship + tax)
    profit = r2(merch - (q * cost_at(q) + 40.00))
    return dict(q=q, balls=q * 12, each=price_at(q), per_ball=price_at(q) / 12, merch=merch, ship=ship, tax=tax,
                grand=grand, profit=profit)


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
.next { margin-top: auto; }
"""


def build():
    opts = [option(q) for q in QUANTITIES]
    logo = b.logo_uri()
    brand = f'<img class="logo" src="{logo}" alt="{b.e(b.CLIENT)}">' if logo else f"<h1>{b.e(b.CLIENT)}</h1>"
    rows = "".join(
        f'<tr><td class="l q"><b>{o["q"]:,} boxes</b><span>{o["balls"]:,} balls</span></td>'
        f'<td>{b.money(o["each"])}</td><td>{b.money(o["merch"])}</td><td>{b.money(o["ship"])}</td>'
        f'<td>{b.money(o["tax"])}</td><td class="t">{b.money(o["grand"])}</td></tr>' for o in opts)
    gal = b.gallery({"photos": PHOTOS})
    body = f"""
<div class="title">
  <div class="lead">
    {brand}
    <div class="doc">
      <h1>Quote</h1>
      <p class="sub">{b.e(NAME)}</p>
    </div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{b.e(b.CLIENT)}</dd></div>
    <div><dt>Prepared by</dt><dd>{b.e(b.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{b.e(DATE)}</dd></div>
    <div><dt>Quantity options</dt><dd>{len(opts)}</dd></div>
  </dl>
</div>
<section class="card one">
  {gal}
  <div class="info">
    <h2>{b.e(NAME)}</h2>
    <p class="sum">{b.e(SUMMARY)}</p>
    <p class="colors"><span>Ball</span>White, 12 per box</p>
    <p class="colors"><span>Logo</span>Full color, one location on every ball</p>
    <p class="colors"><span>Price breaks</span>{b.money(TIERS[0][1])} a box for 12-23, {b.money(TIERS[1][1])} for 24-47, {b.money(TIERS[2][1])} for 48+</p>
  </div>
</section>
<section class="quote-head">
  <h3>Pricing by quantity</h3>
  <table class="qt">
    <thead><tr><th class="l">Quantity</th><th>Per box</th><th>Merchandise</th><th>Est. shipping</th>
      <th>GA sales tax (9%)</th><th>Estimated total</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <p class="note">Merchandise includes the one-time {b.fee(SETUP)} setup. Shipping is a conservative estimate and
  will be confirmed on the final invoice.</p>
</section>
<dl class="terms">
  <div><dt>Production</dt><dd>14 business days after art approval</dd></div>
  <div><dt>Ships to</dt><dd>Columbus, GA 31904</dd></div>
  <div><dt>Ships from</dt><dd>Fairhaven, MA</dd></div>
  <div><dt>Ordering</dt><dd>Sold by the box (12 balls); any quantity from 12 boxes up</dd></div>
</dl>
<section class="next">
  <h3>Next steps</h3>
  <p>Choose a quantity and we will confirm the artwork for your approval, then send the final invoice.</p>
</section>"""
    page = (f'<div class="page first"><main>{body}</main>'
            f'<footer><span></span><span>Page 1 of 1</span></footer></div>')
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{b.e(b.CLIENT)} Quote: {b.e(NAME)}'
           f'</title><style>{CSS}</style></head><body>{page}</body></html>')
    OUT_HTML.write_text(doc, encoding="utf-8")
    subprocess.run([b.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for o in opts:
        print(f'{o["q"]:>4} boxes  {b.money(o["each"])}/box  merch {b.money(o["merch"])}  ship {b.money(o["ship"])}  '
              f'tax {b.money(o["tax"])}  total {b.money(o["grand"])}  profit {b.money(o["profit"])} '
              f'(60% {b.money(o["profit"] * 0.6)})')
    print(f"wrote {OUT_PDF.name}")


if __name__ == "__main__":
    sys.exit(build())
