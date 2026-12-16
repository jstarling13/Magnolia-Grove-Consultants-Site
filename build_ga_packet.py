#!/usr/bin/env python3
"""One PDF with everything quoted for Georgia Power: the product & pricing overview (no recommended
package, quantities or highlights; the client picks) followed by the four single-product quotes.

    python3 build_ga_packet.py   -> Georgia-Power-Full-Packet.pdf
"""
import re
import subprocess
import sys

import build_pricing as bp

OUT = bp.HERE / "Georgia-Power-Full-Packet.pdf"
TMP = bp.HERE / "packet-parts"
SCRATCH_MERGE = sys.argv[1]
DATE = "November 12, 2026"
QUOTES = [  # (html stem, label)
    ("Georgia-Power-Pro-V1-Quote", "Titleist Pro V1 golf balls"),
    ("Georgia-Power-Golf-Set-Quote", "Golf ball, poker chip marker &amp; tee set"),
    ("Georgia-Power-MopToppers-Pen-Quote", "MopToppers screen cleaner stylus pen"),
    ("Georgia-Power-Phone-Stand-Quote", "Clear acrylic phone stand"),
]

bp.PACKAGE, bp.SKIP, bp.DATE = {}, {}, DATE


def price_list():
    ncol = max(len(bp.shown_tiers(p)) for p in bp.client_products())
    rows = ""
    for i, p in enumerate(bp.client_products(), 1):
        tiers = bp.shown_tiers(p)
        cells = "".join(f'<td class="tier"><span>{lo:,}+</span>{bp.each(bp.each_at(p, lo))}</td>' for lo, _, _ in tiers)
        cells += "<td></td>" * (ncol - len(tiers))
        fees = bp.one_time(p)
        rows += (f'<tr><td class="n">{i:02d}</td><td class="nm">{bp.e(p["name"])}</td>{cells}'
                 f'<td class="q">{bp.fee(fees) if fees else "None"}</td></tr>')
    head = (f'<tr><th>No.</th><th>Product</th><th colspan="{ncol}" class="c">Price each, by quantity</th>'
            f'<th class="r">One-time</th></tr>')
    return f'<table class="plist"><thead>{head}</thead><tbody>{rows}</tbody></table>'


CSS = bp.CSS + """
.inside { margin-top: 12pt; }
.inside p { font-size: 9.2pt; line-height: 1.45; margin-bottom: 6pt; max-width: 6.6in; }
.inside ol { list-style: none; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(3, auto); grid-auto-flow: column; gap: 2pt 24pt; }
.inside li { display: flex; justify-content: space-between; font-size: 8.8pt; padding: 2pt 0;
             border-bottom: .75pt solid var(--rule); }
.inside li span { color: var(--mute); }
h3.pl { margin-top: 12pt; }
"""


def main():
    products = bp.client_products()
    chunks = [products[i:i + bp.PER_PAGE] for i in range(0, len(products), bp.PER_PAGE)]
    n_pricing = 1 + len(chunks)
    total = n_pricing + len(QUOTES)
    logo = bp.logo_uri()
    items = f'<li>Product &amp; pricing overview, {len(products)} options<span>Pages 1&ndash;{n_pricing}</span></li>'
    items += "".join(f'<li>Quote: {lbl}<span>Page {n_pricing + i}</span></li>' for i, (_, lbl) in enumerate(QUOTES, 1))
    cover = f"""
<div class="title">
  <div class="lead">
    <img class="logo" src="{logo}" alt="{bp.e(bp.CLIENT)}">
    <div class="doc"><h1>Promotional Merchandise</h1><p class="sub">Products, Pricing &amp; Quotes</p></div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{bp.e(bp.CLIENT)}</dd></div>
    <div><dt>Prepared by</dt><dd>{bp.e(bp.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{DATE}</dd></div>
    <div><dt>Options</dt><dd>{len(products) + len(QUOTES)}</dd></div>
  </dl>
</div>
<section class="inside">
  <h3>What's inside</h3>
  <p>Every product and quote we've put together for Georgia Power, in one place. Pick the items and quantities
  you'd like and we'll send a final quote for your selections.</p>
  <ol>{items}</ol>
</section>
<h3 class="pl">All pricing</h3>
{price_list()}"""
    closing = f"""
<section class="next">
  <h3>Next steps</h3>
  <p>Order totals on these pages include setup and decoration. Shipping and Georgia sales tax are added once you
  choose items and quantities. The quotes on pages {n_pricing + 1}&ndash;{total} include estimated shipping and tax.</p>
</section>"""
    pages = [bp.page(cover, 1, total, first=True)]
    n = 0
    for i, chunk in enumerate(chunks, 2):
        body = ""
        for p in chunk:
            n += 1
            body += bp.card(n, p)
        if i == n_pricing:
            body += closing
        pages.append(bp.page(body, i, total))
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Georgia Power Products, Pricing &amp; Quotes</title>'
           f'<style>{CSS}</style></head><body>{"".join(pages)}</body></html>')
    for bad in ("ecommend", "Robert"):
        if bad in doc:
            raise SystemExit(f"'{bad}' still in the pricing pages")
    TMP.mkdir(exist_ok=True)
    parts = []

    def render(html, stem):
        h, pdf = TMP / f"{stem}.html", TMP / f"{stem}.pdf"
        h.write_text(html, encoding="utf-8")
        pdf.unlink(missing_ok=True)
        subprocess.run([bp.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", h.as_uri()], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        parts.append(str(pdf))

    render(doc, "00-pricing")
    for i, (stem, _) in enumerate(QUOTES, 1):
        html = (bp.HERE / f"{stem}.html").read_text(encoding="utf-8")
        if html.count("Page 1 of 1") != 1 or "ecommend" in html or "Robert" in html:
            raise SystemExit(f"unexpected content in {stem}")
        render(html.replace("Page 1 of 1", f"Page {n_pricing + i} of {total}"), f"{i:02d}-{stem}")
    subprocess.run(["swift", SCRATCH_MERGE, str(OUT), *parts], check=True)
    print(f"wrote {OUT.name}: {total} pages expected")


if __name__ == "__main__":
    main()
