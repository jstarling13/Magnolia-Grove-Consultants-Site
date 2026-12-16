#!/usr/bin/env python3
"""Builds the Georgia Power deal tracker spreadsheet (Georgia-Power-Deal-Tracker.xlsx).

Live workbook: change Include / Qty on the Order Builder sheet and every price, cost, profit, budget and
profit-split figure recalculates. Prices and costs come from price_cost.py (read from ESP+), the fee audit
from audit/group_*.json, and the starting quantities from the recommended package in build_pricing.py.
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation

import build_pricing as b
from price_cost import DATA

HERE = Path(__file__).resolve().parent
OUT = HERE / "Georgia-Power-Deal-Tracker.xlsx"
NTIER = 6
BIG = 10 ** 9  # padding quantity for unused tiers so LOOKUP always finds the last real tier

NAVY, TINT, RULE, INPUT = "1F3A5F", "F3F5F8", "DDE2E8", "FFF4D6"
H_FONT = Font(bold=True, color="FFFFFF")
H_FILL = PatternFill("solid", fgColor=NAVY)
IN_FILL = PatternFill("solid", fgColor=INPUT)
PKG_FILL = PatternFill("solid", fgColor="E3EBF5")
THIN = Border(bottom=Side(style="thin", color=RULE))
MONEY, MONEY4, PCT, INT = '"$"#,##0.00', '"$"#,##0.000', "0.0%", "#,##0"

# ESP+ presentation product ids, for cross-reference with the audit
PRES_ID = {"Collapsible Can Cooler": 504088777, "Men's Relaxed Golf Cap": 504077032, "Women's Ponytail Cap": 504076466,
           "16 ft Locking Tape Measure": 504076373, "The Rebel Umbrella": 504076247, "Tres-Chic Metal Stylus Pen": 504074158,
           "Platinum Golf Kit": 504074150, "Slim Can Cooler": 504061041, "2L Waterproof Dry Bag": 504060959,
           "Basic Manicure Set": 504060939, "Deluxe First Aid Event Kit": 504060913, "Sound Zone Wireless Earbuds": 504060880,
           "Boxed Cleaner Kit": 504060862, "Stainless Steel Cup": 504060823, "Premium Caddy Golf Towel": 504060798,
           "Leatherman® Rev": 504060709, "3-LED Mini Flashlight": 504060690, "Mobile Office Pencil Case": 504060649,
           "3\" × 5\" Waterproof Notebook": 504060615, "Magnetic Wireless Power Bank": 504060584,
           "15 Oz. BruMate Muv Fashion Colors": 504060558, "The Madelyn Cotton Canvas Tote Bag": 504060448}


def header(ws, row, labels, widths=None):
    for i, text in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=text)
        c.font, c.fill = H_FONT, H_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 32
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[col(i)].width = w


def audit_by_id():
    out = {}
    for g in "ABCD":
        for e in json.loads((HERE / "audit" / f"group_{g}.json").read_text()):
            out[int(e["presentation_id"])] = e
    return out


def fee_text(items):
    parts = []
    for it in items or []:
        if isinstance(it, dict):
            amt = it.get("amount", it.get("price", ""))
            amt = f" ${amt:,.2f}" if isinstance(amt, (int, float)) else (f" {amt}" if amt else "")
            parts.append(f"{it.get('name', '')}{amt}".strip())
        else:
            parts.append(str(it))
    return "; ".join(p for p in parts if p)


def tier_row(name):
    """Tier quantities, prices, costs, run prices, run costs, padded to NTIER."""
    d = DATA[name]
    tiers = list(d["tiers"])
    run = d["run"]
    rows = []
    for lo, price, cost in tiers:
        rp, rc = (run[max(k for k in run if k <= lo)] if isinstance(run, dict) else run)
        rows.append((lo, round(price + 1e-9, 2), cost, rp, rc))
    while len(rows) < NTIER:
        last = rows[-1]
        rows.append((BIG,) + last[1:])
    return rows[:NTIER]


def build():
    wb = Workbook()
    audit = audit_by_id()
    names = [p["name"] for p in b.PRODUCTS]

    # ---------------- Price Tiers ----------------
    tw = wb.active
    tw.title = "Price Tiers"
    labels = ["Product"] + [f"Qty {i}" for i in range(1, NTIER + 1)] + [f"Price {i}" for i in range(1, NTIER + 1)] \
        + [f"Cost {i}" for i in range(1, NTIER + 1)] + [f"Run price {i}" for i in range(1, NTIER + 1)] \
        + [f"Run cost {i}" for i in range(1, NTIER + 1)] + ["Setup price", "Setup cost", "Decoration"]
    header(tw, 1, labels, [34] + [9] * (5 * NTIER) + [11, 11, 36])
    for r, n in enumerate(names, 2):
        rows = tier_row(n)
        tw.cell(row=r, column=1, value=n)
        for i, (lo, price, cost, rp, rc) in enumerate(rows):
            tw.cell(row=r, column=2 + i, value=lo).number_format = INT
            tw.cell(row=r, column=2 + NTIER + i, value=price).number_format = MONEY
            tw.cell(row=r, column=2 + 2 * NTIER + i, value=cost).number_format = MONEY4
            tw.cell(row=r, column=2 + 3 * NTIER + i, value=rp).number_format = MONEY
            tw.cell(row=r, column=2 + 4 * NTIER + i, value=rc).number_format = MONEY4
        d = DATA[n]
        tw.cell(row=r, column=2 + 5 * NTIER, value=d["setup"][0]).number_format = MONEY
        tw.cell(row=r, column=3 + 5 * NTIER, value=d["setup"][1]).number_format = MONEY
        tw.cell(row=r, column=4 + 5 * NTIER, value=d["deco"])
    tw.freeze_panes = "B2"
    note_r = len(names) + 3
    tw.cell(row=note_r, column=1, value="Prices are ESP+ catalog prices (what the client pays, rounded to the cent as ESP+ presents them); "
            "costs are what we pay the supplier. Unused tier slots repeat the last tier at qty 1,000,000,000.").font = Font(italic=True, color="5F6B7A")

    def rng(r, block):  # block 0=qty 1=price 2=cost 3=run price 4=run cost
        a = 2 + block * NTIER
        return f"'Price Tiers'!${col(a)}${r}:${col(a + NTIER - 1)}${r}"

    # ---------------- Order Builder ----------------
    ob = wb.create_sheet("Order Builder", 0)
    cols = ["Product", "Include? (Y/N)", "Qty", "Min qty", "Client price each", "Run charge each", "Setup (client)",
            "Client total", "Our cost each", "Our run cost each", "Setup (our cost)", "Our total cost", "Gross profit",
            "Margin %", "Profit per piece", "Likely extra fees (audit)", "Unknowns to confirm", "Deal rating (1-5)"]
    header(ob, 1, cols, [34, 10, 9, 9, 11, 11, 11, 13, 11, 11, 11, 13, 13, 9, 10, 46, 46, 9])
    yn = DataValidation(type="list", formula1='"Y,N"', allow_blank=False)
    ob.add_data_validation(yn)
    first, last = 2, 1 + len(names)
    for i, n in enumerate(names):
        r, tr = first + i, 2 + i
        q = b.PACKAGE.get(n, 0)
        p = next(p for p in b.PRODUCTS if p["name"] == n)
        minq = b.shown_tiers(p)[0][0]
        a = audit.get(PRES_ID[n], {})
        cc = a.get("charges_classified", {}) if isinstance(a.get("charges_classified"), dict) else {}
        likely = fee_text(cc.get("b_required_missing")) + ("; " if cc.get("b_required_missing") and cc.get("c_likely_optional") else "") \
            + fee_text(cc.get("c_likely_optional"))
        vals = {
            1: n, 2: "Y" if q else "N", 3: q or minq, 4: f"='Price Tiers'!B{tr}",
            5: f'=IF($B{r}="Y",IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,1)}),0),0)',
            6: f'=IF($B{r}="Y",IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,3)}),0),0)',
            7: f"=IF($B{r}=\"Y\",'Price Tiers'!{col(2 + 5 * NTIER)}{tr},0)",
            8: f"=IF($B{r}=\"Y\",$C{r}*($E{r}+$F{r})+$G{r},0)",
            9: f'=IF($B{r}="Y",IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,2)}),0),0)',
            10: f'=IF($B{r}="Y",IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,4)}),0),0)',
            11: f"=IF($B{r}=\"Y\",'Price Tiers'!{col(3 + 5 * NTIER)}{tr},0)",
            12: f"=IF($B{r}=\"Y\",$C{r}*($I{r}+$J{r})+$K{r},0)",
            13: f"=$H{r}-$L{r}",
            14: f"=IF($H{r}>0,$M{r}/$H{r},0)",
            15: f"=IF(AND($B{r}=\"Y\",$C{r}>0),$M{r}/$C{r},0)",
            16: likely or "None found", 17: "; ".join(map(str, a.get("unknowns", []))) or "", 18: a.get("deal_rating", ""),
        }
        for c, v in vals.items():
            cell = ob.cell(row=r, column=c, value=v)
            cell.border = THIN
            if c in (5, 6, 7, 8, 11, 12, 13, 15):
                cell.number_format = MONEY
            elif c in (9, 10):
                cell.number_format = MONEY4
            elif c == 14:
                cell.number_format = PCT
            elif c in (3, 4):
                cell.number_format = INT
            if c in (16, 17):
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        ob.cell(row=r, column=2).fill = IN_FILL
        ob.cell(row=r, column=3).fill = IN_FILL
        yn.add(f"B{r}")
    ob.conditional_formatting.add(f"A{first}:A{last}", FormulaRule(formula=[f'$B{first}="Y"'], fill=PKG_FILL, font=Font(bold=True)))
    ob.conditional_formatting.add(f"C{first}:C{last}", FormulaRule(formula=[f'AND($B{first}="Y",$C{first}<$D{first})'],
                                                                  fill=PatternFill("solid", fgColor="F8D7DA")))
    tr_ = last + 2
    ob.cell(row=tr_, column=1, value="TOTAL (included items)").font = Font(bold=True)
    for c, f in {3: f'=SUMIF(B{first}:B{last},"Y",C{first}:C{last})', 8: f"=SUM(H{first}:H{last})",
                 12: f"=SUM(L{first}:L{last})", 13: f"=SUM(M{first}:M{last})", 14: f"=IF(H{tr_}>0,M{tr_}/H{tr_},0)"}.items():
        cell = ob.cell(row=tr_, column=c, value=f)
        cell.font = Font(bold=True)
        cell.number_format = PCT if c == 14 else (INT if c == 3 else MONEY)
    ob.cell(row=tr_ + 2, column=1, value="Yellow cells are inputs. Set Include to Y/N and type any quantity; prices follow the "
            "supplier's price breaks. A red Qty means it is below that item's minimum.").font = Font(italic=True, color="5F6B7A")
    ob.freeze_panes = "B2"

    # ---------------- Dashboard ----------------
    db = wb.create_sheet("Dashboard", 0)
    db.column_dimensions["A"].width = 38
    db.column_dimensions["B"].width = 18
    db.column_dimensions["C"].width = 60
    db["A1"] = "Georgia Power — Deal Dashboard"
    db["A1"].font = Font(bold=True, size=16, color=NAVY)
    db["A2"] = f"Prices and costs from ESP+ (Ga power order presentation), {b.DATE}. Edit yellow cells here and on Order Builder."
    db["A2"].font = Font(italic=True, color="5F6B7A")
    ob_tot = f"'Order Builder'!"
    rows = [
        ("Client budget", 8000, MONEY, True, "Georgia Power's total budget"),
        ("Shipping & tax reserve (estimate)", 0, MONEY, True, "Not in any price. Enter an estimate once freight is quoted"),
        ("Client merchandise total", f"={ob_tot}H{tr_}", MONEY, False, "What the client pays for the items (incl. setup/run)"),
        ("Client total incl. reserve", "=B6+B5", MONEY, False, ""),
        ("Budget remaining", "=B4-B7", MONEY, False, "Negative = over budget"),
        ("Our cost (suppliers)", f"={ob_tot}L{tr_}", MONEY, False, "What we pay suppliers for the same items"),
        ("Gross profit", f"={ob_tot}M{tr_}", MONEY, False, "Client merchandise total − our cost"),
        ("Gross margin", "=IF(B6>0,B10/B6,0)", PCT, False, ""),
        ("Pieces ordered", f"={ob_tot}C{tr_}", INT, False, ""),
        ("Our share of profit", 0.60, PCT, True, "Profit split with partner (enter our %)"),
        ("Our profit", "=B10*B13", MONEY, False, ""),
        ("Partner's profit", "=B10*(1-B13)", MONEY, False, ""),
    ]
    for i, (label, val, fmt, is_input, note) in enumerate(rows, 4):
        db.cell(row=i, column=1, value=label).font = Font(bold=not is_input)
        c = db.cell(row=i, column=2, value=val)
        c.number_format = fmt
        if is_input:
            c.fill = IN_FILL
        db.cell(row=i, column=3, value=note).font = Font(color="5F6B7A")
        for cc in (1, 2, 3):
            db.cell(row=i, column=cc).border = THIN
    db.conditional_formatting.add("B8", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F8D7DA")))
    db["A18"] = "Note: our share is set to 60%. Change B13 if the split runs the other way."
    db["A18"].font = Font(italic=True, color="5F6B7A")

    # ---------------- Margin Ranking ----------------
    mr = wb.create_sheet("Margin Ranking")
    header(mr, 1, ["Rank", "Product", "Qty priced", "Client total", "Our cost", "Gross profit", "Margin %", "Product margin",
                   "Setup margin", "In package?"], [6, 34, 10, 13, 13, 13, 10, 12, 12, 11])
    r2 = lambda v: round(v + 1e-9, 2)

    def line(n, q):
        d = DATA[n]
        tier = [t for t in d["tiers"] if t[0] <= q][-1]
        run = d["run"]
        rp, rc = (run[max(k for k in run if k <= q)] if isinstance(run, dict) else run)
        return q * (r2(tier[1]) + rp) + d["setup"][0], q * (tier[2] + rc) + d["setup"][1]

    ranked = []
    for p in b.PRODUCTS:
        n = p["name"]
        q = b.PACKAGE.get(n) or b.shown_tiers(p)[0][0]
        pr, c = line(n, q)
        d = DATA[n]
        ranked.append(((pr - c) / pr, n, q, pr, c, 1 - d["tiers"][0][2] / d["tiers"][0][1],
                       (1 - d["setup"][1] / d["setup"][0]) if d["setup"][0] else None))
    for i, (m, n, q, pr, c, pm, sm) in enumerate(sorted(ranked, reverse=True), 2):
        vals = [i - 1, n, q, pr, c, pr - c, m, pm, sm if sm is not None else "no setup", "Yes" if n in b.PACKAGE else ""]
        for j, v in enumerate(vals, 1):
            cell = mr.cell(row=i, column=j, value=v)
            cell.border = THIN
            cell.number_format = {3: INT, 4: MONEY, 5: MONEY, 6: MONEY, 7: PCT, 8: PCT, 9: PCT}.get(j, "General")
    mr.cell(row=len(ranked) + 3, column=2, value="Priced at the package quantity if in the package, otherwise at the item's minimum. "
            "Margin includes setup and run charges.").font = Font(italic=True, color="5F6B7A")

    # ---------------- Fee Audit ----------------
    fa = wb.create_sheet("Fee Audit")
    header(fa, 1, ["Product", "Supplier", "Qty audited", "PDF total", "True cost (required)", "True cost (incl. likely)",
                   "Gap vs PDF", "Required fees missing from PDF", "Likely extra fees", "Unknown / quote-on-request",
                   "Rating", "Why"], [34, 18, 10, 12, 13, 13, 11, 40, 40, 44, 7, 50])
    for i, n in enumerate(names, 2):
        a = audit.get(PRES_ID[n], {})
        cc = a.get("charges_classified", {}) if isinstance(a.get("charges_classified"), dict) else {}
        qty = b.PACKAGE.get(n) or b.shown_tiers(next(p for p in b.PRODUCTS if p["name"] == n))[0][0]
        vals = [n, a.get("supplier", ""), qty,
                a.get("pdf_total"), a.get("true_cost_required"), a.get("true_cost_with_likely"),
                (a.get("true_cost_with_likely") or 0) - (a.get("pdf_total") or 0),
                fee_text(cc.get("b_required_missing")) or "None", fee_text(cc.get("c_likely_optional")) or "None",
                "; ".join(map(str, a.get("unknowns", []))), a.get("deal_rating"), a.get("deal_reason", "")]
        for j, v in enumerate(vals, 1):
            cell = fa.cell(row=i, column=j, value=v)
            cell.border = THIN
            cell.alignment = Alignment(wrap_text=j >= 8, vertical="top")
            if j in (4, 5, 6, 7):
                cell.number_format = MONEY
    fa.freeze_panes = "B2"

    # ---------------- Supplier Questions ----------------
    sq = wb.create_sheet("Supplier Questions")
    header(sq, 1, ["Product", "Question to confirm before ordering", "Answer", "Done?"], [34, 90, 40, 8])
    r = 2
    for n in names:
        if n not in b.PACKAGE:
            continue
        for u in audit.get(PRES_ID[n], {}).get("unknowns", []):
            sq.cell(row=r, column=1, value=n)
            sq.cell(row=r, column=2, value=str(u)).alignment = Alignment(wrap_text=True, vertical="top")
            sq.cell(row=r, column=3).fill = IN_FILL
            sq.cell(row=r, column=4).fill = IN_FILL
            r += 1
    sq.cell(row=r + 1, column=1, value="Package items only. Freight is not listed in ESP+ for any product; get it quoted.").font = Font(italic=True, color="5F6B7A")

    wb.save(OUT)
    print(f"wrote {OUT.name}: sheets {wb.sheetnames}")


if __name__ == "__main__":
    build()
