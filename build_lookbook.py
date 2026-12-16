#!/usr/bin/env python3
"""Benton's Airbnb Gifting 2026 lookbook, remade with Magnolia Grove prices (every item under his indicative retail).

    python3 build_lookbook.py   -> Omnicom-Airbnb-Lookbook.pdf

Our price is at or below ESP+ catalog (never above), set under Benton's retail. Costs are ESP+ net (Nov 11, 2026).
"""
import base64
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = "Omnicom-Airbnb-Lookbook"
PINK = "#FF385C"

# option, title, tag, why, branding, retail text, retail compare value, our price, catalog, cost, min, photo, swap-note
ITEMS = [
    # Fees from ESP+ product pages, Nov 12, 2026. Cost includes the logo; none of these has a per-order setup fee.
    # 1 Dagne Dover DD-LAN-MD1001: $126 + $20/unit embroidery (code Z, at cost). Min 20.
    (1, "Dagne Dover Landon Carryall", "Premium Travel Option",
     "The ultimate petite duffle bag for travel. We quote the Medium, one size up from the petite.",
     "Your logo embroidered on the bag, included in the price. Digital transfer or PVC patch also available.",
     "$170", 170, 165.00, 230.00, 146.00, 20, "41-lb-landon", None),
    # 2 imprintID SNT415, embroidery 1 location 8,000 stitches included: $192.65 / $115.59 at 12.
    (2, "Samsonite Paralux Weekender Duffel", "Premium Travel Option",
     "Travel-ready, polished, unisex.",
     "Your logo embroidered on the front pocket, included in the price. Away charges $35 per unit for logo embroidery on top of the bag.",
     "$198 + $35 logo", 233, 169.00, 192.65, 115.59, 12, "40-airbnb-samsonite-paralux", "Away Everywhere Duffle"),
    # 3 imprintID SNT420, embroidery included: $112.65 / $67.59 at 12.
    (3, "Samsonite UpLIFT Weekender Duffel", "Stylish Weekend Escape Gift",
     "Strong lifestyle appeal; useful for short trips and staycations.",
     "Your logo embroidered on the front pocket, included in the price.",
     "$118 - $148", 118, 112.00, 112.65, 67.59, 12, "41-lb-uplift", "Béis Weekender"),
    # 4 Premco YCCA20C customized (printed logo included): $155 / $131.75 at 10. 31-61 business days.
    (4, "YETI Camino 20 Carryall", "Durable, elevated everyday tote",
     "Great for travel, beach days, errands, and outdoor use.",
     "Your logo printed on the bag through YETI's custom program, included in the price. Allow 31 to 61 business days for production.",
     "$140", 140, 139.00, 155.00, 131.75, 10, "41-lb-yeti", None),
    # 5 Links Unlimited ROAM2US1, unimprinted only, no fees. White.
    (5, "Sonos Roam 2", "Premium Tech Gift",
     "Portable waterproof speaker with broad appeal and no sizing.",
     "Ships in Sonos retail packaging (white). Recommend a premium Airbnb-branded sleeve or gift box, available as an add-on.",
     "$179", 179, 169.00, 179.00, 159.31, 1, "41-lb-sonos", None),
    # 6 Birdiebox 147025059, sold embroidered only, no charges listed.
    (6, "lululemon Everywhere Backpack 22L", "Daily-Use Gift",
     "Office, gym, and travel; approachable but still elevated.",
     "Your logo embroidered, included in the price.",
     "$78 - $98", 78, 74.00, 78.00, 70.20, 1, "41-lb-lulu", None),
    # 7 Links Unlimited CM251400AM, unimprinted only, no fees.
    (7, "Ember Mug 3, 14 oz", "Workday Upgrade",
     "Temperature-controlled coffee mug; ideal for home and office.",
     "Ships in Ember's gift box. Recommend a custom gift box and note, available as an add-on.",
     "$90 - $149", 149, 129.00, 149.95, 89.97, 1, "41-lb-ember", None),
]


def img(stem):
    p = HERE / "photos" / f"{stem}.jpg"
    return "data:image/jpeg;base64," + base64.b64encode(p.read_bytes()).decode()


def money(v):
    return f"${v:,.2f}".replace(".00", "") if v == int(v) else f"${v:,.2f}"


CSS = f"""
@page {{ size: 10in 5.625in; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: "Avenir Next", "Helvetica Neue", Arial, sans-serif; color: #222; }}
.s {{ width: 10in; height: 5.625in; position: relative; overflow: hidden; page-break-after: always; background: #fff; }}
.s:last-child {{ page-break-after: auto; }}
.cover h1 {{ position: absolute; top: 1.85in; width: 100%; text-align: center; font-size: 40pt; font-weight: 400; letter-spacing: -.01em; }}
.cover .yr {{ position: absolute; top: 2.85in; width: 100%; text-align: center; font-size: 20pt; color: #666; }}
.cover .by {{ position: absolute; top: 3.45in; width: 100%; text-align: center; font-size: 10.5pt; color: #888; letter-spacing: .04em; }}
.bar {{ position: absolute; left: 0; right: 0; bottom: 0; height: .72in; background: {PINK}; }}
.txt {{ position: absolute; left: .42in; top: .5in; width: 5.2in; }}
.txt h1 {{ font-size: 24pt; font-weight: 400; line-height: 1.12; letter-spacing: -.01em; }}
.opt {{ font-size: 11.5pt; color: #6a6a6a; margin-top: 12pt; }}
.swap {{ font-size: 9pt; color: #6a6a6a; margin-top: 4pt; font-style: italic; }}
.tag {{ font-size: 11.5pt; font-weight: 700; color: #E31C5F; margin-top: 16pt; }}
.p {{ font-size: 10.5pt; line-height: 1.42; margin-top: 8pt; }}
.price {{ position: absolute; left: .42in; bottom: .45in; width: 5.0in; display: flex; align-items: stretch; border: 1pt solid #e4e4e4; border-radius: 8pt; overflow: hidden; }}
.price > div {{ padding: 9pt 13pt; }}
.price .ours {{ background: {PINK}; color: #fff; min-width: 1.95in; }}
.price .lbl {{ font-size: 7.5pt; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; opacity: .9; }}
.price .big {{ font-size: 25pt; font-weight: 700; line-height: 1.1; margin-top: 2pt; }}
.price .big span {{ font-size: 9pt; font-weight: 500; }}
.price .ret {{ flex: 1; display: flex; flex-direction: column; justify-content: center; }}
.price .ret .was {{ font-size: 12pt; color: #888; text-decoration: line-through; margin-top: 2pt; }}
.price .ret .save {{ font-size: 10.5pt; font-weight: 700; color: #1a7f4b; margin-top: 3pt; }}
.price .ret .min {{ font-size: 8pt; color: #888; margin-top: 3pt; }}
.ph {{ position: absolute; top: 0; bottom: 0; right: .55in; width: 3.55in; display: flex; align-items: center; justify-content: center; background: #f4f2f1; }}
.ph img {{ max-width: 100%; max-height: 100%; object-fit: contain; }}
.ph.sq {{ background: #fff; }}
.ph.sq img {{ max-width: 92%; }}
.sum h1 {{ position: absolute; left: .42in; top: .42in; font-size: 24pt; font-weight: 400; }}
.sum table {{ position: absolute; left: .42in; right: .42in; top: 1.15in; border-collapse: collapse; font-size: 10.5pt; width: 9.16in; }}
.sum th {{ text-align: left; font-size: 7.5pt; letter-spacing: .1em; text-transform: uppercase; color: #888; font-weight: 700; padding: 0 8pt 6pt; border-bottom: 1pt solid #ddd; }}
.sum td {{ padding: 6.5pt 8pt; border-bottom: .75pt solid #eee; }}
.sum td.r, .sum th.r {{ text-align: right; }}
.sum td.ours {{ font-weight: 700; color: #E31C5F; }}
.sum td.save {{ color: #1a7f4b; font-weight: 700; }}
.sum td.was {{ color: #888; }}
.sum .note {{ position: absolute; left: .42in; right: .42in; bottom: .38in; font-size: 8.8pt; line-height: 1.45; color: #555; }}
.end .c {{ position: absolute; top: 1.7in; width: 100%; text-align: center; }}
.end h1 {{ font-size: 26pt; font-weight: 400; }}
.end p {{ font-size: 11pt; color: #555; margin-top: 10pt; line-height: 1.5; }}
"""


def product_slide(it):
    n, title, tag, why, brand, rtxt, rval, price, catalog, cost, mq, photo, swap = it
    save = rval - price
    pct = round(save / rval * 100)
    sw = f'<p class="swap">Our match for the {swap}, which isn\'t sold through our suppliers</p>' if swap else ""
    sq = " sq" if "samsonite" in photo or "uplift" in photo else ""
    mintxt = f"Minimum {mq}" if mq > 1 else "No minimum"
    return f"""<section class="s">
  <div class="txt">
    <h1>{title}</h1>
    <p class="opt">Option {n:02d}</p>{sw}
    <p class="tag">{tag}</p>
    <p class="p">Why it works: {why}</p>
    <p class="p">Branding Route: {brand}</p>
  </div>
  <div class="price">
    <div class="ours"><p class="lbl">Our price</p><p class="big">{money(price)} <span>/ gift</span></p></div>
    <div class="ret"><p class="lbl" style="color:#888">Indicative retail</p><p class="was">{rtxt}</p>
      <p class="save">You save {money(save)} per gift ({pct}%)</p><p class="min">{mintxt}</p></div>
  </div>
  <div class="ph{sq}"><img src="{img(photo)}" alt=""></div>
</section>"""


def build():
    rows = ""
    for n, title, tag, why, brand, rtxt, rval, price, *_ in ITEMS:
        rows += (f'<tr><td>{n:02d}</td><td>{title}</td><td class="r was">{rtxt}</td>'
                 f'<td class="r ours">{money(price)}</td><td class="r save">{money(rval - price)}</td></tr>')
    slides = [f"""<section class="s cover"><h1>Airbnb Gifting Options</h1><p class="yr">2026</p>
<p class="by">PRICED BY MAGNOLIA GROVE CONSULTANTS</p><div class="bar"></div></section>"""]
    slides += [product_slide(it) for it in ITEMS]
    slides.append(f"""<section class="s sum"><h1>Price summary</h1>
<table><tr><th>Option</th><th>Gift</th><th class="r">Indicative retail</th><th class="r">Our price</th><th class="r">You save / gift</th></tr>{rows}</table>
<p class="note">Every gift is priced below its indicative retail. Prices are per gift for the product, the same basis as the retail
prices in your deck. Send us your quantity, logo and in-hand date and we'll send one all-in price per gift, with your logo and
ground shipping included. Alo sweatshirts: we're confirming styles, pricing and logo options with our Alo supplier.</p>
<div class="bar" style="height:.12in"></div></section>""")
    slides.append(f"""<section class="s end"><div class="c"><h1>Thank you</h1>
<p>Ben Garcia &nbsp;·&nbsp; Magnolia Grove Consultants</p></div><div class="bar"></div></section>""")
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Airbnb Gifting Options 2026</title>'
           f'<style>{CSS}</style></head><body>{"".join(slides)}</body></html>')
    out_html, out_pdf = HERE / f"{OUT}.html", HERE / f"{OUT}.pdf"
    out_html.write_text(doc, encoding="utf-8")
    out_pdf.unlink(missing_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", out_html.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not out_pdf.exists() or out_pdf.stat().st_size < 10_000:
        raise SystemExit("Chrome did not write the PDF")
    tot = 0
    for n, title, *_r in ITEMS:
        rval, price, catalog, cost = _r[4], _r[5], _r[6], _r[7]
        assert price < rval and price <= catalog and price > cost, title
        p = price - cost
        print(f"{n} {title:36s} retail {rval:>6} ours {money(price):>8} (catalog {money(catalog):>8}) cost {money(cost):>8} "
              f"profit {money(round(p, 2)):>7} our60 {money(round(p * .6, 2)):>7}")
    print("wrote", out_pdf.name)


if __name__ == "__main__":
    build()
