#!/usr/bin/env python3
"""Premium (pitch-book style) version of the Airbnb lookbook, in the Airbnb deck's pink palette.

    python3 build_lookbook_premium.py   -> Omnicom-Airbnb-Lookbook-Premium.pdf

Data (prices, costs, photos) comes from build_lookbook.ITEMS.
"""
import subprocess

from PIL import Image

from build_lookbook import CHROME, HERE, ITEMS, img, money

OUT = "Omnicom-Airbnb-Lookbook-Premium"
RAUSCH, DEEP, DARK, INK, MUTE, TEAL = "#FF385C", "#E31C5F", "#C8104F", "#222222", "#717171", "#00787D"

TITLES = {
    1: "The Landon Carryall brings premium travel style at $165 with your logo, under its $170 retail",
    2: "Samsonite Paralux matches the Away Duffle for $64 less per gift, logo included in Away's math",
    3: "Samsonite UpLIFT delivers the B&eacute;is weekend look at $112 with your logo, below the $118&ndash;$148 range",
    4: "The YETI Camino 20 is the exact pick at $139 with your logo, under its $140 blank retail",
    5: "The Sonos Roam 2 is the exact pick at $169, $10 under retail",
    6: "The lululemon Everywhere Backpack comes in at $74 with your logo, below the $78&ndash;$98 range",
    7: "The 14 oz Ember Mug 3 comes in at $129, $20 under retail",
}
TITLES[2] = "The Samsonite Paralux matches the Away Duffle at $64 less per gift"

CSS = f"""
@page {{ size: 10in 5.625in; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: "Helvetica Neue", Arial, sans-serif; color: {INK}; }}
.s {{ width: 10in; height: 5.625in; position: relative; overflow: hidden; page-break-after: always; background: #fff; }}
.s:last-child {{ page-break-after: auto; }}

.band {{ position: absolute; left: 0; right: 0; top: 0; height: .78in; overflow: hidden;
  background: linear-gradient(100deg, {DARK} 0%, {DEEP} 38%, {RAUSCH} 100%); }}
.band::before {{ content: ""; position: absolute; top: 0; bottom: 0; right: 0; left: 50%;
  background:
    radial-gradient(ellipse 1.6in .5in at 82% 30%, rgba(255,255,255,.22), transparent 70%),
    radial-gradient(ellipse 1.1in .35in at 64% 85%, rgba(255,255,255,.12), transparent 70%),
    repeating-linear-gradient(100deg, rgba(255,255,255,.06) 0 1.5px, transparent 1.5px 18px);
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 60%); }}
.band h1 {{ position: absolute; left: .4in; right: 1.1in; top: 50%; transform: translateY(-50%);
  color: #fff; font-size: 15.5pt; font-weight: 400; line-height: 1.22; letter-spacing: -.005em; }}

.lbl {{ font-size: 7.6pt; font-weight: 700; color: {INK}; padding-bottom: 3pt; border-bottom: .75pt solid #d9d9d9; }}
.foot {{ position: absolute; left: .4in; right: .4in; bottom: .2in; height: .4in; }}
.mark {{ position: absolute; left: 0; bottom: .1in; font-family: "Baskerville", "Didot", Georgia, serif; font-size: 11.5pt; letter-spacing: .01em; color: {INK}; }}
.mark b {{ color: {DEEP}; font-weight: 400; }}
.src {{ position: absolute; left: 0; bottom: 0; font-size: 5.6pt; color: #999; }}
.pg {{ position: absolute; right: 0; bottom: 0; width: .36in; height: .36in; border-radius: 50%;
  border: 1.6pt dashed {RAUSCH}; display: flex; align-items: center; justify-content: center; font-size: 6.5pt; font-weight: 700; color: {DEEP}; }}
.pg::after {{ content: ""; position: absolute; inset: 3pt; border-radius: 50%; border: .6pt solid #f3b3c3; }}

/* cover */
.cover .hero {{ position: absolute; left: 0; right: 0; top: 0; height: 3.55in; overflow: hidden;
  background: linear-gradient(110deg, {DARK} 0%, {DEEP} 35%, {RAUSCH} 100%); }}
.cover .hero::before {{ content: ""; position: absolute; top: 0; bottom: 0; right: 0; left: 45%;
  background:
    radial-gradient(ellipse 3in 1.2in at 80% 25%, rgba(255,255,255,.20), transparent 70%),
    radial-gradient(ellipse 2in .8in at 62% 80%, rgba(255,255,255,.10), transparent 70%),
    repeating-linear-gradient(110deg, rgba(255,255,255,.06) 0 1.5px, transparent 1.5px 22px);
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 65%); }}
.cover .k {{ position: absolute; left: .6in; top: 1.25in; color: rgba(255,255,255,.85); font-size: 9pt; letter-spacing: .18em; font-weight: 700; }}
.cover h1 {{ position: absolute; left: .6in; top: 1.55in; color: #fff; font-size: 36pt; font-weight: 300; letter-spacing: -.01em; }}
.cover .sub {{ position: absolute; left: .6in; top: 2.45in; color: rgba(255,255,255,.92); font-size: 13pt; font-weight: 300; }}
.cover .meta {{ position: absolute; left: .6in; top: 4.0in; font-size: 9.5pt; color: {MUTE}; line-height: 1.7; }}
.cover .meta b {{ color: {INK}; font-weight: 600; }}
.cover .mark {{ left: .6in; bottom: .45in; font-size: 15pt; }}

/* product */
.photo {{ position: absolute; left: .4in; top: 1.0in; width: 3.7in; bottom: .78in; border: .75pt solid #d9d9d9;
  background: #f7f6f5; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
.photo.wh {{ background: #fff; }}
.photo img {{ max-width: 100%; max-height: 100%; object-fit: contain; }}
.photo.wh img {{ max-width: 90%; max-height: 90%; }}
.right {{ position: absolute; left: 4.45in; right: .4in; top: 1.0in; }}
.tiles {{ display: grid; grid-template-columns: 1.25fr 1fr 1fr; gap: 8pt; margin-top: 7pt; }}
.tile {{ border: .9pt solid #c9c9c9; padding: 7pt 9pt 8pt; }}
.tile.hi {{ border: 1.2pt solid {RAUSCH}; background: #fff5f7; }}
.tile .n {{ font-size: 21pt; font-weight: 500; color: {DEEP}; line-height: 1.05; }}
.tile .n small {{ font-size: 8pt; font-weight: 400; color: {MUTE}; }}
.tile .n.was {{ white-space: nowrap; color: #9a9a9a; font-size: 15pt; text-decoration: line-through; text-decoration-thickness: 1pt; padding-top: 5pt; }}
.tile .n.sv {{ color: {TEAL}; font-size: 17pt; padding-top: 3pt; }}
.tile .c {{ font-size: 7.4pt; color: {MUTE}; margin-top: 3pt; }}
.pts {{ margin-top: 14pt; }}
.pt {{ display: flex; gap: 9pt; margin-top: 9pt; }}
.pt i {{ flex: none; width: 15pt; height: 15pt; border-radius: 50%; border: 1pt solid {INK}; font-style: normal;
  font-size: 7.5pt; font-weight: 700; display: flex; align-items: center; justify-content: center; margin-top: 1pt; }}
.pt div {{ font-size: 8.8pt; line-height: 1.42; color: #333; }}
.pt div b {{ display: block; font-size: 8.8pt; color: {INK}; }}

/* summary */
.kpis {{ position: absolute; left: .4in; top: 1.05in; width: 2.2in; }}
.kpi {{ text-align: center; margin-bottom: 15pt; }}
.kpi .n {{ font-size: 21pt; color: {DEEP}; font-weight: 500; }}
.kpi .c {{ font-size: 8.2pt; color: {MUTE}; margin-top: 2pt; line-height: 1.35; }}
.chart {{ position: absolute; left: 2.9in; right: .4in; top: 1.0in; }}
.legend {{ font-size: 7pt; color: {MUTE}; margin-top: 5pt; }}
.legend span {{ display: inline-block; width: 7pt; height: 7pt; margin: 0 3pt -1pt 10pt; }}
.row {{ display: grid; grid-template-columns: 1.95in 1fr; align-items: center; margin-top: 10pt; }}
.row .nm {{ font-size: 7.8pt; color: #333; line-height: 1.2; padding-right: 6pt; }}
.bars div {{ height: 10pt; position: relative; }}
.bars .r {{ background: #c4c4c4; }}
.bars .o {{ background: linear-gradient(90deg, {DEEP}, {RAUSCH}); margin-top: 2pt; }}
.bars div span {{ position: absolute; left: 100%; top: 0; padding-left: 4pt; font-size: 6.8pt; white-space: nowrap; color: {MUTE}; }}
.bars .o span {{ color: {DEEP}; font-weight: 700; }}

/* table */
table {{ position: absolute; left: .4in; right: .4in; top: 1.02in; width: 9.2in; border-collapse: collapse; font-size: 8.4pt; }}
th {{ font-size: 7pt; font-weight: 700; text-align: left; padding: 4pt 6pt; border-bottom: .9pt solid {INK}; vertical-align: bottom; }}
td {{ padding: 9pt 6pt; border-bottom: .6pt solid #e2e2e2; }}
tr:nth-child(even) td {{ background: #fafafa; }}
.r {{ text-align: right; }}
td.o, th.o {{ border-left: 1.1pt dashed {RAUSCH}; border-right: 1.1pt dashed {RAUSCH}; text-align: right; }}
th.o {{ border-top: 1.1pt dashed {RAUSCH}; color: {DEEP}; }}
tr:last-child td.o {{ border-bottom: 1.1pt dashed {RAUSCH}; }}
td.o {{ color: {DEEP}; font-weight: 700; }}
td.sv {{ color: {TEAL}; font-weight: 700; text-align: right; }}
td.was {{ color: #8a8a8a; text-align: right; }}
.tnote {{ position: absolute; left: .4in; right: .4in; top: 4.5in; font-size: 7.4pt; color: {MUTE}; line-height: 1.45; }}

/* next steps */
.lineup {{ position: absolute; left: .4in; top: 1.05in; width: 4.6in; bottom: .8in; border: 1pt solid {DEEP}; padding: 14pt 10pt 8pt; }}
.lineup .cap {{ position: absolute; top: -6pt; left: 50%; transform: translateX(-50%); background: #fff; padding: 0 6pt; font-size: 7.6pt; font-weight: 700; color: {DEEP}; }}
.grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 7pt 8pt; height: 100%; }}
.g {{ display: flex; flex-direction: column; align-items: center; justify-content: flex-end; }}
.g .im {{ flex: 1; width: 100%; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
.g img {{ max-width: 92%; max-height: .95in; object-fit: contain; mix-blend-mode: multiply; }}
.g p {{ font-size: 6.6pt; text-align: center; color: #333; margin-top: 3pt; line-height: 1.2; }}
.g p b {{ color: {DEEP}; }}
.g.alo .im {{ font-family: "Baskerville", Georgia, serif; font-size: 15pt; color: #bbb; }}
.steps {{ position: absolute; left: 5.35in; right: .4in; top: 1.05in; }}
.steps .pt div {{ font-size: 8.8pt; }}
"""


def foot(n, src="Prices per gift include your logo where noted and all supplier fees. Shipping is quoted separately. Indicative retail as listed in the Airbnb Gifting 2026 deck."):
    return (f'<div class="foot"><p class="mark">Magnolia Grove <b>Consultants</b></p>'
            f'<p class="src">{src}</p><div class="pg">{n}</div></div>')


def band(t):
    return f'<div class="band"><h1>{t}</h1></div>'


def cover():
    return f"""<section class="s cover"><div class="hero">
  <p class="k">AIRBNB GIFTING 2026</p><h1>Gift Options &amp; Pricing</h1>
  <p class="sub">Seven gifts from your list, sourced and priced below indicative retail</p></div>
  <div class="meta"><b>Prepared for</b> Benton Austin, Omnicom<br><b>Prepared by</b> Ben Garcia, Magnolia Grove Consultants<br><b>Date</b> November 2026</div>
  <p class="mark">Magnolia Grove <b>Consultants</b></p></section>"""


def summary(pg):
    total = sum(it[6] - it[7] for it in ITEMS)
    best = max(ITEMS, key=lambda it: (it[6] - it[7]) / it[6])
    best_pct = round((best[6] - best[7]) / best[6] * 100)
    exact = sum(1 for it in ITEMS if not it[12])
    mx = max(it[6] for it in ITEMS)
    rows = ""
    for it in ITEMS:
        n, title, *_ = it
        rtxt, rval, price = it[5], it[6], it[7]
        rows += (f'<div class="row"><p class="nm">{n:02d} &nbsp;{title}</p><div class="bars">'
                 f'<div class="r" style="width:{rval / mx * 78:.1f}%"><span>{rtxt}</span></div>'
                 f'<div class="o" style="width:{price / mx * 78:.1f}%"><span>{money(price)}</span></div></div></div>')
    return f"""<section class="s">{band("Every gift on your list is sourced and priced below its indicative retail")}
  <div class="kpis">
    <div class="kpi"><p class="n">7</p><p class="c">Gifts sourced<br>({exact} exact picks, {7 - exact} close matches)</p></div>
    <div class="kpi"><p class="n">{money(total)}</p><p class="c">Saved across one of each gift<br>vs. indicative retail</p></div>
    <div class="kpi"><p class="n">Up to {best_pct}%</p><p class="c">Savings per gift<br>(Paralux vs. Away + logo fee)</p></div>
  </div>
  <div class="chart"><p class="lbl">Price per gift: indicative retail vs. Magnolia Grove</p>
    <p class="legend"><span style="background:#c4c4c4;margin-left:0"></span>Indicative retail<span style="background:{RAUSCH}"></span>Our price</p>
    {rows}</div>
  {foot(pg)}</section>"""


def edge_bg(photo):
    im = Image.open(HERE / "photos" / f"{photo}.jpg").convert("RGB")
    w, h = im.size
    px = [im.getpixel((x, y)) for x in (2, w // 2, w - 3) for y in (2, h - 3)]
    return "#%02x%02x%02x" % tuple(sorted(c[i] for c in px)[len(px) // 2] for i in range(3))


def product(it, pg):
    n, title, tag, why, brand, rtxt, rval, price, catalog, cost, mq, photo, swap = it
    save = rval - price
    pct = round(save / rval * 100)
    wh = " wh" if "samsonite" in photo or "uplift" in photo else ""
    mintxt = f"Minimum order of {mq}." if mq > 1 else "No minimum order."
    pick = (f"<b>Your pick</b>Our match for the {swap}, which isn't sold through our suppliers. {mintxt}"
            if swap else f"<b>Your pick</b>The exact item from your list. {mintxt}")
    return f"""<section class="s">{band(TITLES[n])}
  <div class="photo{wh}" style="background:{edge_bg(photo)}"><img src="{img(photo)}" alt=""></div>
  <div class="right">
    <p class="lbl">Option {n:02d} &nbsp;|&nbsp; {title} &nbsp;|&nbsp; {tag}</p>
    <div class="tiles">
      <div class="tile hi"><p class="n">{money(price)} <small>/ gift</small></p><p class="c">{"Our price, logo included" if brand.startswith("Your logo") else "Our price, ships in retail box"}</p></div>
      <div class="tile"><p class="n was"{' style="font-size:11.5pt;padding-top:8pt"' if len(rtxt) > 10 else ""}>{rtxt}</p><p class="c">Indicative retail</p></div>
      <div class="tile"><p class="n sv">{money(save)} <small>({pct}%)</small></p><p class="c">Savings per gift</p></div>
    </div>
    <div class="pts"><p class="lbl">Key considerations</p>
      <div class="pt"><i>1</i><div><b>Why it works</b>{why}</div></div>
      <div class="pt"><i>2</i><div><b>Branding route</b>{brand}</div></div>
      <div class="pt"><i>3</i><div>{pick}</div></div>
    </div>
  </div>
  {foot(pg)}</section>"""


def table(pg):
    rows = ""
    for it in ITEMS:
        n, title, tag, why, brand, rtxt, rval, price, catalog, cost, mq, photo, swap = it
        save = rval - price
        rows += (f'<tr><td>{n:02d}</td><td>{title}</td><td>{swap or "Exact item"}</td><td>{"Included" if brand.startswith("Your logo") else "Retail packaging"}</td><td class="was">{rtxt}</td>'
                 f'<td class="o">{money(price)}</td><td class="sv">{money(save)}</td><td class="sv">{round(save / rval * 100)}%</td>'
                 f'<td class="r">{mq if mq > 1 else "None"}</td></tr>')
    total = sum(it[6] - it[7] for it in ITEMS)
    return f"""<section class="s">{band("Pricing summary: Magnolia Grove vs. indicative retail")}
  <table><tr><th>Option</th><th>Gift</th><th>In place of</th><th>Your logo</th><th class="r">Indicative retail</th><th class="o">Our price</th>
  <th class="r">Savings / gift</th><th class="r">Savings %</th><th class="r">Minimum</th></tr>{rows}</table>
  <p class="tnote">Savings across one of each gift: <b style="color:{TEAL}">{money(total)}</b>. Prices are per gift and include your logo where noted, plus all
  setup and decoration fees. The only addition is shipping, quoted once we have your ship-to address and in-hand date.
  Paralux savings compare against Away's $198 retail plus its $35 per-unit logo embroidery.</p>
  {foot(pg)}</section>"""


def next_steps(pg):
    cells = ""
    for it in ITEMS:
        n, title, *_ = it
        cells += (f'<div class="g"><div class="im"><img src="{img(it[11])}" alt=""></div>'
                  f'<p>{title}<br><b>{money(it[7])}</b></p></div>')
    cells += '<div class="g alo"><div class="im">Alo</div><p>Alo sweatshirts<br><b>Pricing to follow</b></p></div>'
    steps = [
        ("Choose your gifts", "Pick one or more options from this lineup."),
        ("Share quantity, in-hand date and ship-to", "We'll confirm production time and quote the shipping that meets your date."),
        ("Send your logo files", "We'll confirm the logo method for each gift and send a proof before anything is made."),
        ("Approve your quote", "Your quote shows the per-gift prices in this lookbook with every fee included; only shipping is added. Alo sweatshirt options will follow."),
    ]
    pts = "".join(f'<div class="pt"><i>{i}</i><div><b>{h}</b>{t}</div></div>' for i, (h, t) in enumerate(steps, 1))
    return f"""<section class="s">{band("Next steps to lock in your gifts")}
  <div class="lineup"><p class="cap">Gift lineup</p><div class="grid">{cells}</div></div>
  <div class="steps"><p class="lbl">Next steps</p>{pts}
    <p style="font-size:8.6pt;color:{MUTE};margin-top:16pt;line-height:1.45">Questions? Contact Ben Garcia at Magnolia Grove Consultants.</p></div>
  {foot(pg, "Prices per gift include your logo where noted and all supplier fees; shipping is quoted separately. Alo pricing is being confirmed with our Alo supplier.")}</section>"""


def build():
    slides = [cover(), summary(2)]
    slides += [product(it, i + 3) for i, it in enumerate(ITEMS)]
    slides += [table(len(ITEMS) + 3), next_steps(len(ITEMS) + 4)]
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Airbnb Gifting 2026 - Gift Options &amp; Pricing</title>'
           f'<style>{CSS}</style></head><body>{"".join(slides)}</body></html>')
    out_html, out_pdf = HERE / f"{OUT}.html", HERE / f"{OUT}.pdf"
    out_html.write_text(doc, encoding="utf-8")
    out_pdf.unlink(missing_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", out_html.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not out_pdf.exists() or out_pdf.stat().st_size < 10_000:
        raise SystemExit("Chrome did not write the PDF")
    print("wrote", out_pdf.name, len(slides), "slides")


if __name__ == "__main__":
    build()
