#!/usr/bin/env python3
"""One-page good / better / best quote: three products side by side at one quantity.

    python3 build_options.py    -> Bullet-USA-Sunshade-Options.pdf

Prices are ESP+ catalog prices at the quantity's tier (no markup). Shipping uses build_quote's band model unless the
supplier includes it. Products read in ESP+ on Nov 10, 2026:
  SC Promo AJK045 (553742477), Promos Selection PSIS0063 (556032037), Flyer Sourcing EYJH054 (555529203).
"""
import base64
import subprocess

import build_pricing as b
from build_quote import CROSS_BAND, CSS as QUOTE_CSS, freight, r2

QTY = 1500
CLIENT = "Bullet USA"
OUT = "Bullet-USA-Sunshade-Options"

OPTIONS = [
    dict(tier="Value", name="Reflective Twist-Fold Shade", photo="27-sunshade-car",
         price=3.083, cost=1.85, setup=(50.00, 50.00),
         ship=freight(dict(carton=(150, 45.0, (20, 15, 10)), band=CROSS_BAND), QTY),
         specs=[("Size", '59" x 27.5"'),
                ("Material", "190T polyester, silver reflective back, spring frame"),
                ("Print", "Full color, edge to edge"),
                ("Production", "About 10 weeks (ocean)"),
                ("Rush", "About 3 weeks by air, extra cost")]),
    dict(tier="Mid-range", name="Sublimated Shade with Pouch", photo="28-mid-psis",
         price=4.94, cost=2.964, setup=(50.00, 30.00), ship=0.0,
         specs=[("Size", '57.1" x 27.6"'),
                ("Material", "170T silver-coated fabric, black back, storage pouch"),
                ("Print", "Full-color sublimation, 55\" x 25\" print area"),
                ("Production", "7 business days"),
                ("Rush", "5 business days")]),
    dict(tier="Premium · fastest", name="Full-Print Windshield Shade", photo="28-high-eyjh",
         price=8.51, cost=5.106, setup=(50.00, 35.00),
         ship=freight(dict(carton=(100, 33.0, (22, 20, 18)), band=CROSS_BAND), QTY),
         specs=[("Size", '51" x 28"'),
                ("Material", "Polyester, folds flat"),
                ("Print", "Printed across the entire front"),
                ("Production", "5-7 business days"),
                ("Rush", "1-3 business days")]),
]

FAQ = [
    ("Setup and art fees", "$50 one-time on every option, no other art fees. Free digital proof first."),
    ("Shipping to Miami, FL", "Included in Option 2. Options 1 and 3 are estimates, confirmed on invoice."),
    ("Pre-production sample", "Available on any option; the factory confirms cost and timing."),
    ("Lead times", "From art approval. Rush pricing is confirmed before you commit."),
]

CSS = QUOTE_CSS + """
.intro { display: flex; gap: 14pt; align-items: center; margin-top: 9pt; }
.intro img { width: 0.75in; height: 0.75in; object-fit: cover; border-radius: 4pt; border: .75pt solid var(--rule); }
.intro p { font-size: 9.6pt; line-height: 1.45; }
.intro p b { color: var(--accent); }
.opts { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10pt; margin-top: 9pt; }
.opt { border: .75pt solid var(--rule); border-radius: 5pt; padding: 8pt 9pt 9pt; display: flex; flex-direction: column; }
.opt .ph { height: 0.9in; display: flex; align-items: center; justify-content: center; background: #fff; }
.opt .ph img { max-width: 100%; max-height: 100%; object-fit: contain; }
.opt .tier { font-size: 7pt; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--accent);
             margin-top: 6pt; }
.opt h2 { font-size: 10.4pt; margin-top: 1pt; }
.opt .px { font-size: 15pt; font-weight: 700; color: var(--accent); margin-top: 3pt; }
.opt .px span { font-size: 8pt; font-weight: 400; color: var(--mute); }
.opt dl { margin-top: 5pt; }
.opt dl div { font-size: 7.8pt; line-height: 1.3; padding: 1.8pt 0; border-top: .5pt solid var(--rule); }
.opt dt { display: inline; font-weight: 600; }
.opt dt::after { content: ": "; }
.opt dd { display: inline; }
.compact .terms div:first-child { grid-column: auto; }
.terms { margin-top: 7pt; }
.compact .next { padding-top: 5pt; }
.compact .quote-head { margin-top: 7pt; }
"""


def build():
    rows, cards = "", ""
    for i, o in enumerate(OPTIONS):
        o["merch"] = r2(QTY * o["price"]) + o["setup"][0]
        o["total"] = r2(o["merch"] + o["ship"])
        o["profit"] = r2(o["merch"] - (QTY * o["cost"] + o["setup"][1]))
        ship = "Included" if o["ship"] == 0 else b.money(o["ship"])
        rows += (f'<tr><td class="l q"><b>Option {i + 1}: {b.e(o["tier"])}</b><span>{b.e(o["name"])}</span></td>'
                 f'<td>{b.each(o["price"])}</td><td>{b.money(o["merch"])}</td><td>{ship}</td>'
                 f'<td class="t">{b.money(o["total"])}</td></tr>')
        specs = "".join(f"<div><dt>{b.e(k)}</dt><dd>{b.e(v)}</dd></div>" for k, v in o["specs"])
        cards += (f'<div class="opt"><div class="ph"><img src="{b.photo_uri(o["photo"])}" alt=""></div>'
                  f'<p class="tier">Option {i + 1} · {b.e(o["tier"])}</p><h2>{b.e(o["name"])}</h2>'
                  f'<p class="px">{b.each(o["price"])} <span>each at {QTY:,}</span></p><dl>{specs}</dl></div>')
    logo = base64.b64encode((b.HERE / "logo-bullet-stacked.png").read_bytes()).decode()
    brand = ('<span style="display:inline-block;background:#FF3954;padding:8pt 11pt;border-radius:5pt">'
             f'<img class="logo" src="data:image/png;base64,{logo}" alt="{CLIENT}" style="height:0.8in;display:block"></span>')
    faq = "".join(f"<div><dt>{b.e(k)}</dt><dd>{b.e(v)}</dd></div>" for k, v in FAQ)
    body = f"""
<div class="title">
  <div class="lead">
    {brand}
    <div class="doc"><h1>Quote</h1><p class="sub">Custom Full-Color Windshield Sunshades</p></div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{CLIENT}</dd></div>
    <div><dt>Prepared by</dt><dd>{b.e(b.PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>November 10, 2026</dd></div>
    <div><dt>Quantity</dt><dd>{QTY:,}</dd></div>
  </dl>
</div>
<section class="intro">
  <img src="{b.photo_uri("27-sunshade-chiquita")}" alt="">
  <p>Three ways to put your <b>Chiquita</b> design on {QTY:,} windshield sunshades, from best value to fastest turnaround.
  Every option is printed in full color with your artwork.</p>
</section>
<div class="opts">{cards}</div>
<section class="quote-head">
  <h3>Pricing for {QTY:,} sunshades</h3>
  <table class="qt">
    <thead><tr><th class="l">Option</th><th>Per sunshade</th><th>Merchandise</th><th>Est. shipping</th>
      <th>Estimated total</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
  <p class="note">Merchandise includes the one-time $50 setup. Shipping estimates will be confirmed on the final invoice.
  Prices do not include sales tax.</p>
</section>
<dl class="terms">{faq}</dl>
<p class="note" style="margin-top:8pt"><b>Next step:</b> pick an option and send the final artwork, and we will send a digital proof for approval.</p>"""
    page = f'<div class="page first compact"><main>{body}</main><footer><span></span><span>Page 1 of 1</span></footer></div>'
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{CLIENT} Quote: Sunshade Options</title>'
           f'<style>{CSS}</style></head><body>{page}</body></html>')
    out_html, out_pdf = b.HERE / f"{OUT}.html", b.HERE / f"{OUT}.pdf"
    out_html.write_text(doc, encoding="utf-8")
    out_pdf.unlink(missing_ok=True)
    subprocess.run([b.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", out_html.as_uri()],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not out_pdf.exists() or out_pdf.stat().st_size < 10_000:
        raise SystemExit(f"Chrome did not write {out_pdf.name}")
    for o in OPTIONS:
        print(f'{o["tier"]:18s} {b.each(o["price"])}  merch {b.money(o["merch"])}  ship {b.money(o["ship"])}  '
              f'total {b.money(o["total"])}  profit {b.money(o["profit"])} (60% {b.money(o["profit"] * 0.6)})')
    print(f"wrote {out_pdf.name}")


if __name__ == "__main__":
    build()
