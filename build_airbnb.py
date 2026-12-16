#!/usr/bin/env python3
"""Airbnb gifting options for Benton Austin (Omnicom): Benton's 7 picks matched to ESP+ products.

    python3 build_airbnb.py   -> Omnicom-Airbnb-Gift-Options.pdf

Prices are ESP+ catalog prices at each item's lowest quantity (read Nov 11, 2026), before logo and shipping.
Away and Beis are not sold through ESP+ suppliers, so Samsonite weekenders stand in for them.
"""
import subprocess

import build_pricing as b
from build_quote import CSS as QUOTE_CSS

OUT = "Omnicom-Airbnb-Gift-Options"
ITEMS = [  # (option, name, their pick or None, price, min qty, supplier, photo, cost)
    (1, "Dagne Dover Landon Carryall (Medium)", None, 210.00, 20, "Dagne Dover", "40-airbnb-landon", 126.00),
    (2, "Samsonite Paralux Weekender Duffel", "Away Everywhere Duffle", 169.99, 1, "Indigo", "40-airbnb-samsonite-paralux", 101.994),
    (3, "Samsonite UpLIFT Weekender Duffel", "Béis Weekender", 150.45, 6, "Gemline", "40-airbnb-samsonite-uplift", 75.225),
    (4, "YETI Camino Carryall 20", None, 140.00, 6, "Premco Associates", "40-airbnb-yeti", 119.00),
    (5, "Sonos Roam 2", None, 179.00, 1, "Links Unlimited", "40-airbnb-sonos", 159.31),
    (6, "lululemon Everywhere Backpack 22L", None, 78.00, 1, "Birdiebox", "40-airbnb-lulu", 70.20),
    (7, "Ember Mug 3, 14 oz", None, 149.95, 1, "Links Unlimited", "40-airbnb-ember", 89.97),
]

CSS = QUOTE_CSS + """
.intro { font-size: 9.6pt; line-height: 1.45; margin-top: 9pt; }
.grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 9pt; margin-top: 10pt; }
.it { border: .75pt solid var(--rule); border-radius: 5pt; padding: 7pt 8pt 8pt; }
.it .ph { height: 1.15in; display: flex; align-items: center; justify-content: center; }
.it .ph img { max-width: 100%; max-height: 100%; object-fit: contain; }
.it .n { font-size: 7pt; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--accent); margin-top: 6pt; }
.it h2 { font-size: 9.8pt; margin-top: 1pt; line-height: 1.25; }
.it .sw { font-size: 7.6pt; color: var(--mute); margin-top: 2pt; }
.it .px { font-size: 14pt; font-weight: 700; color: var(--accent); margin-top: 4pt; }
.it .px span { font-size: 7.6pt; font-weight: 400; color: var(--mute); }
.it.alo { display: flex; flex-direction: column; justify-content: center; background: #f6f7f9; }
.it.alo p { font-size: 8.4pt; line-height: 1.4; margin-top: 4pt; }
"""


def build():
    cards = ""
    for n, name, pick, price, mq, sup, photo, _ in ITEMS:
        sw = f'<p class="sw">In place of the {b.e(pick)}, which isn\'t sold through our suppliers</p>' if pick else ""
        cards += (f'<div class="it"><div class="ph"><img src="{b.photo_uri(photo)}" alt=""></div>'
                  f'<p class="n">Option {n:02d}</p><h2>{b.e(name)}</h2>{sw}'
                  f'<p class="px">{b.money(price)} <span>each, from {mq}</span></p></div>')
    cards += ('<div class="it alo"><p class="n">Also requested</p><h2>Alo sweatshirts</h2>'
              '<p>We\'re confirming styles, pricing and logo options with our Alo supplier and will follow up.</p></div>')
    body = f"""
<div class="title">
  <div class="lead"><span></span>
    <div class="doc"><h1>Gift Options</h1><p class="sub">Airbnb Gifting 2026</p></div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>Benton Austin, Omnicom</dd></div>
    <div><dt>Prepared by</dt><dd>{b.e(b.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>November 11, 2026</dd></div>
    <div><dt>Options</dt><dd>7 + Alo</dd></div>
  </dl>
</div>
<p class="intro">Each gift from your list, sourced through our suppliers. Five are the exact items you picked. Away and B&eacute;is
aren't available through our suppliers, so we've matched them with comparable Samsonite weekenders.</p>
<div class="grid">{cards}</div>
<section class="next">
  <h3>Next steps</h3>
  <p>Prices are per gift at each item's starting quantity. Send us your quantity, logo and in-hand date, and we'll send one
  all-in price per gift with your logo and shipping included.</p>
</section>"""
    page = f'<div class="page first compact"><main>{body}</main><footer><span></span><span>Page 1 of 1</span></footer></div>'
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Airbnb Gift Options</title>'
           f'<style>{CSS}</style></head><body>{page}</body></html>')
    out_html, out_pdf = b.HERE / f"{OUT}.html", b.HERE / f"{OUT}.pdf"
    out_html.write_text(doc, encoding="utf-8")
    out_pdf.unlink(missing_ok=True)
    subprocess.run([b.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", out_html.as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not out_pdf.exists() or out_pdf.stat().st_size < 10_000:
        raise SystemExit(f"Chrome did not write {out_pdf.name}")
    for n, name, pick, price, mq, sup, _, cost in ITEMS:
        p = price - cost
        print(f"{n} {name:40s} {b.money(price):>9} cost {b.money(cost):>9} profit/ea {b.money(p):>8} ours {b.money(p*.6):>7}  {sup}")
    print(f"wrote {out_pdf.name}")


if __name__ == "__main__":
    build()
