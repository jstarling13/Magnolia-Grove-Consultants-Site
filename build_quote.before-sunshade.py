#!/usr/bin/env python3
"""One-page product quotes for Georgia Power, in the same format as the proposal (build_pricing.py).

    python3 build_quote.py prov1      -> Georgia-Power-Pro-V1-Quote.pdf
    python3 build_quote.py golfset    -> Georgia-Power-Golf-Set-Quote.pdf

Each quote shows one row per quantity: price per unit, merchandise (with the one-time setup), estimated shipping,
Georgia sales tax (9%, ZIP 31904, freight taxable) and the estimated total. Shipping is the deal tracker's band model
(build_tracker.py) at the Expected level; carton contents are estimates where ESP+ does not give usable carton data.
"""
import math
import subprocess
import sys

import build_pricing as b

# Band model (build_tracker.BANDS): $ base per carton, $ per billable lb, by distance from the ship point to 31904
LONG_BAND, MID_BAND = (16.00, 0.65), (14.00, 0.45)   # 801-1,500 mi / 301-800 mi
MIN_SHIPMENT, DIM_DIVISOR = 15.00, 139

QUOTES = {
    # Ball Pro FGB0083, CPN-207051660 (ESP+, read Oct 29, 2026). Priced per box of 12; base price includes a full-color
    # (1-4 color pad print) logo in one location; $50 setup. Ships from Fairhaven, MA (about 1,050 mi). ESP+ gives only the
    # box (7.5 x 5.25 x 1.75 in, 24 oz), so the carton (24 boxes, 37 lb, 16 x 12 x 9 in) is an estimate.
    "prov1": dict(
        date="October 29, 2026", out="Georgia-Power-Pro-V1-Quote",
        name="Titleist Pro V1 Golf Balls",
        summary="The #1 ball in golf: Titleist Pro V1, 12 white balls per box, each ball printed with your full-color logo.",
        details=[("Ball", "White, 12 per box"), ("Logo", "Full color, one location on every ball")],
        unit="box", units="boxes", sub=lambda q: f"{q * 12:,} balls",
        tiers=[(12, 71.00, 49.70), (24, 70.29, 49.203), (48, 68.86, 48.202)],   # (min qty, price, our cost)
        setup=(50.00, 40.00), quantities=[12, 24, 48], photos=[("25-prov1", "")],
        carton=(24, 37.0, (16, 12, 9)), band=LONG_BAND,
        terms=[("Production", "14 business days after art approval"), ("Ships to", "Columbus, GA 31904"),
               ("Ships from", "Fairhaven, MA"), ("Ordering", "Sold by the box (12 balls); any quantity from 12 boxes up")]),
    # imprintID GTGS042, CPN-562632318 (ESP+, read Nov 2, 2026). Price includes a full-color digital print in one location;
    # $50 imprint charge per order. Ships from Manassas, VA (about 650 mi). ESP+ lists 288 per carton at 9 lb in a
    # 6 x 12 x 8 in box, which cannot hold 288 tubes, so the carton (48 tubes, 12 lb, 16 x 12 x 14 in) is an estimate.
    "golfset": dict(
        date="November 2, 2026", out="Georgia-Power-Golf-Set-Quote",
        name="Golf Ball, Poker Chip Marker & Tee Set",
        summary="A clear gift tube with a golf ball, a poker-chip ball marker and 12 tees, all with your full-color logo.",
        details=[("Contents", "1 golf ball, 1 poker-chip ball marker, 12 tees"),
                 ("Logo", "Full color on the ball, marker and tees")],
        unit="set", units="sets", sub=None,
        tiers=[(72, 10.44, 6.264), (144, 10.24, 6.144), (288, 10.05, 6.03), (576, 9.85, 5.91)],
        setup=(50.00, 40.00), quantities=[72, 144, 288, 576], photos=[("26-golf-set", "")],
        carton=(48, 12.0, (16, 12, 14)), band=MID_BAND,
        terms=[("Production", "5-7 business days after art approval, plus transit"), ("Ships to", "Columbus, GA 31904"),
               ("Ships from", "Manassas, VA"), ("Ordering", "Any quantity from 72 sets up")]),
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


def option(c, q):
    price, cost = at(c["tiers"], q, 1), at(c["tiers"], q, 2)
    merch = r2(q * price) + c["setup"][0]
    ship = freight(c, q)
    tax = r2(b.TAX_RATE * (merch + ship))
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
.next { margin-top: auto; }
"""


def build(key):
    c = QUOTES[key]
    opts = [option(c, q) for q in c["quantities"]]
    logo = b.logo_uri()
    brand = f'<img class="logo" src="{logo}" alt="{b.e(b.CLIENT)}">' if logo else f"<h1>{b.e(b.CLIENT)}</h1>"
    rows = "".join(
        f'<tr><td class="l q"><b>{o["q"]:,} {c["units"]}</b>'
        + (f'<span>{c["sub"](o["q"])}</span>' if c["sub"] else "") + "</td>"
        f'<td>{b.each(o["each"])}</td><td>{b.money(o["merch"])}</td><td>{b.money(o["ship"])}</td>'
        f'<td>{b.money(o["tax"])}</td><td class="t">{b.money(o["grand"])}</td></tr>' for o in opts)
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
    <div><dt>Prepared for</dt><dd>{b.e(b.CLIENT)}</dd></div>
    <div><dt>Prepared by</dt><dd>{b.e(b.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{b.e(c["date"])}</dd></div>
    <div><dt>Quantity options</dt><dd>{len(opts)}</dd></div>
  </dl>
</div>
<section class="card one">
  {b.gallery({"photos": c["photos"]})}
  <div class="info">
    <h2>{b.e(c["name"])}</h2>
    <p class="sum">{b.e(c["summary"])}</p>
    {details}
    <p class="colors"><span>Price breaks</span>{b.e(breaks(c))}</p>
  </div>
</section>
<section class="quote-head">
  <h3>Pricing by quantity</h3>
  <table class="qt">
    <thead><tr><th class="l">Quantity</th><th>Per {c["unit"]}</th><th>Merchandise</th><th>Est. shipping</th>
      <th>GA sales tax (9%)</th><th>Estimated total</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <p class="note">Merchandise includes the one-time {b.fee(c["setup"][0])} setup. Shipping is a conservative estimate and
  will be confirmed on the final invoice.</p>
</section>
<dl class="terms">{terms}</dl>
<section class="next">
  <h3>Next steps</h3>
  <p>Choose a quantity and we will confirm the artwork for your approval, then send the final invoice.</p>
</section>"""
    page = f'<div class="page first"><main>{body}</main><footer><span></span><span>Page 1 of 1</span></footer></div>'
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{b.e(b.CLIENT)} Quote: {b.e(c["name"])}'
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
