#!/usr/bin/env python3
"""Builds the Georgia Power deal tracker spreadsheet (Georgia-Power-Deal-Tracker.xlsx).

Live workbook: change Include / Qty on the Order Builder sheet and every price, cost, freight, sales tax, budget,
profit and profit-split figure recalculates. Prices and costs come from price_cost.py (read from ESP+), the fee audit
from audit/group_*.json, carton / ship-from data from ESP+ (SHIP below), and the starting quantities from the
recommended package in build_pricing.py (read at build time, never hard-coded here).

Sheets: Dashboard, Order Builder, Shipping & Tax, Scenarios, Price Tiers, Margin Ranking, Fee Audit, Supplier Questions.
"""
import json
import math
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
BUDGET = getattr(b, "BUDGET_AMOUNT", 8000)

NAVY, TINT, RULE, INPUT = "1F3A5F", "F3F5F8", "DDE2E8", "FFF4D6"
GRAY = "5F6B7A"
H_FONT = Font(bold=True, color="FFFFFF")
H_FILL = PatternFill("solid", fgColor=NAVY)
SEC_FILL = PatternFill("solid", fgColor="E3EBF5")
IN_FILL = PatternFill("solid", fgColor=INPUT)
PKG_FILL = PatternFill("solid", fgColor="E3EBF5")
RED_FILL = PatternFill("solid", fgColor="F8D7DA")
AMBER_FILL = PatternFill("solid", fgColor="FFE8B3")
GREEN_FILL = PatternFill("solid", fgColor="D4EDDA")
EST_FILL = PatternFill("solid", fgColor="FCE4D6")  # carton data we had to estimate (still editable)
THIN = Border(bottom=Side(style="thin", color=RULE))
TOP = Border(top=Side(style="thin", color=NAVY), bottom=Side(style="double", color=NAVY))
NOTE = Font(italic=True, color=GRAY)
MONEY, MONEY4, PCT, INT, LB = '"$"#,##0.00', '"$"#,##0.000', "0.0%", "#,##0", '#,##0.0" lb"'

# ESP+ presentation product ids, for cross-reference with the audit and the ESP+ shipping helper
PRES_ID = {"Collapsible Can Cooler": 504088777, "Men's Relaxed Golf Cap": 504077032, "Women's Ponytail Cap": 504076466,
           "16 ft Locking Tape Measure": 504076373, "The Rebel Umbrella": 504076247, "Tres-Chic Metal Stylus Pen": 504074158,
           "Platinum Golf Kit": 504074150, "Slim Can Cooler": 504061041, "2L Waterproof Dry Bag": 504060959,
           "Basic Manicure Set": 504060939, "Deluxe First Aid Event Kit": 504060913, "Sound Zone Wireless Earbuds": 504060880,
           "Boxed Cleaner Kit": 504060862, "Stainless Steel Cup": 504060823, "Premium Caddy Golf Towel": 504060798,
           "Leatherman® Rev": 504060709, "3-LED Mini Flashlight": 504060690, "Mobile Office Pencil Case": 504060649,
           "3\" × 5\" Waterproof Notebook": 504060615, "Magnetic Wireless Power Bank": 504060584,
           "15 Oz. BruMate Muv Fashion Colors": 504060558, "The Madelyn Cotton Canvas Tote Bag": 504060448,
           "Large Canvas Boat Tote": 504089534, "The Rebel Inverted Umbrella": 504089484,
           "Two-Tone Inversion Umbrella": 504089481, "Full-Color Slim Can Cooler": 504089283}

SHIP_TO = "Georgia Power, 680 Mountain Dr, Hamilton, GA 31811 (Harris County)"

# Shipping data read from ESP+ (presentation "Ga power order", product Shipping/Production attributes) on Oct 14, 2026.
# fob: ESP+ "FOB/Shipping Point" (None = not listed). miles: approximate road miles from the FOB to Hamilton, GA 31811
# (our estimate; None = unknown ship point, priced in the farthest band). carton: (units per carton, carton lb, L, W, H in).
# est: carton fields NOT in ESP+ that we estimated (listed so the sheet can mark them). made: country of origin.
SHIP = {
    "Collapsible Can Cooler": dict(sup="WBPromotion", fob=None, miles=None, made="China", lead="4 business days",
                                   carton=(500, 15, 20, 16, 14), est="units, weight, dims",
                                   flag="HIGH: no US ship point in ESP+; shipping is a REQUIRED quote-on-request charge with 2/4/7-day "
                                        "options, which suggests it ships from overseas. Get a freight quote and in-hands date before committing."),
    "Men's Relaxed Golf Cap": dict(sup="Direct Caps", fob="Norcross, GA 30071 (also Gardena, CA; Arlington, TX)", miles=110,
                                   made="China", lead="1-3 days blank; 7-10 days decorated", carton=(144, 28, 30, 9, 19), est=""),
    "Women's Ponytail Cap": dict(sup="Flyer Sourcing Inc", fob=None, miles=None, made="Not listed", lead="5-7 business days",
                                 carton=(100, 16.5, 18, 16, 18), est=""),
    "16 ft Locking Tape Measure": dict(sup="Gold Bond", fob="Hixson, TN 37343", miles=200, made="Not listed",
                                      lead="3-5 business days after proof", carton=(100, 30, 18, 12, 12), est="units, weight, dims"),
    "The Rebel Umbrella": dict(sup="Peerless Umbrella Co Inc", fob="Newark, NJ 07105", miles=880, made="China",
                               lead="7-10 business days", carton=(25, 34, 32, 10, 10), est=""),
    "Tres-Chic Metal Stylus Pen": dict(sup="Goldstar", fob="San Diego, CA 92154", miles=2100, made="Not listed",
                                       lead="4 business days", carton=(100, 4, 12, 10, 6), est="dims"),
    "Platinum Golf Kit": dict(sup="Ball Pro / Diversified Quality Kitchenware", fob="Golden Valley, MN 55422", miles=1100,
                              made="Not listed (decorated USA)", lead="5-7 business days", carton=(25, 30, 20, 16, 16),
                              est="units, weight, dims"),
    "Slim Can Cooler": dict(sup="First Stage Promotion", fob=None, miles=None, made="China", lead="5-8 business days",
                            carton=(500, 10, 24, 14, 17), est=""),
    "2L Waterproof Dry Bag": dict(sup="Top Line Promos Inc", fob=None, miles=None, made="China", lead="9 business days",
                                  carton=(100, 37, 20, 16, 16), est=""),
    "Basic Manicure Set": dict(sup="Promoful/PMGOA", fob="Orlando, FL 32809", miles=400, made="China (decorated USA)",
                               lead="7-9 business days", carton=(250, 20, 16, 12, 10), est="dims (ESP+ shows 1x1x1)"),
    "Deluxe First Aid Event Kit": dict(sup="Evans Manufacturing, LLC", fob="Garden Grove, CA 92841", miles=2150,
                                       made="China (assembled & decorated USA)", lead="5 business days after art approval",
                                       carton=(500, 35, 18, 18, 15), est=""),
    "Sound Zone Wireless Earbuds": dict(sup="Hit Promotional Products", fob="Largo, FL 33777", miles=390, made="China",
                                        lead="5 business days", carton=(10, 8, 18, 10, 7), est=""),
    "Boxed Cleaner Kit": dict(sup="Clothpromotions Plus", fob="Boca Raton, FL 33487", miles=570, made="Not listed",
                              lead="3-12 business days", carton=(100, 20, 16, 16, 12), est="units, weight, dims"),
    "Stainless Steel Cup": dict(sup="Lifeel Inc", fob=None, miles=None, made="Not listed", lead="Not listed",
                                carton=(240, 28.66, 20.47, 18.11, 15.35), est=""),
    "Premium Caddy Golf Towel": dict(sup="Ball Pro / Diversified Quality Kitchenware", fob=None, miles=None, made="Not listed",
                                     lead="3-5 business days", carton=(50, 25, 20, 16, 12), est="units, weight, dims"),
    "Leatherman® Rev": dict(sup="Compass Industries Inc", fob="Buffalo, NY 14225", miles=930, made="U.S.A.",
                            lead="7-10 business days", carton=(24, 18, 11, 7, 6), est=""),
    "3-LED Mini Flashlight": dict(sup="ANYTIME PROMO INC", fob="Los Angeles, CA 90801", miles=2150, made="Not listed",
                                  lead="7 business days", carton=(500, 28.66, 21.65, 11.42, 12.2), est=""),
    "Mobile Office Pencil Case": dict(sup="Gemline", fob="Lawrence, MA 01843", miles=1150, made="China (decorated USA)",
                                      lead="Not listed (FastTrack rush available)", carton=(100, 18, 13, 25, 11), est=""),
    "3\" × 5\" Waterproof Notebook": dict(sup="4U PROMOTION INC", fob="Los Angeles, CA 90001", miles=2150, made="China",
                                         lead="15 business days", carton=(200, 28.66, 13.0, 12.2, 5.9),
                                         est="", note="ESP+ lists 13 kg, 33x31x15 cm; converted"),
    "Magnetic Wireless Power Bank": dict(sup="Brand Promos Inc", fob=None, miles=None, made="China", lead="7 business days",
                                         carton=(50, 30, 20, 14, 12), est=""),
    "15 Oz. BruMate Muv Fashion Colors": dict(sup="Hit Promotional Products", fob="Largo, FL 33777", miles=390, made="China",
                                              lead="10 business days", carton=(12, 17, 17, 17, 8), est=""),
    "The Madelyn Cotton Canvas Tote Bag": dict(sup="Hit Promotional Products", fob="Largo, FL 33777", miles=390, made="China",
                                               lead="7 business days", carton=(10, 22, 25, 17, 13), est=""),
    "Large Canvas Boat Tote": dict(sup="Premium Imprint Gift Promotion Inc", fob=None, miles=None, made="Not listed",
                                   lead="5-7 business days", carton=(20, 33, 35, 17, 13), est=""),
    "The Rebel Inverted Umbrella": dict(sup="I Promotion Pro Inc", fob="Fredericksburg, TX 78624", miles=1000, made="China",
                                        lead="7-9 business days", carton=(25, 34, 32, 14, 10), est=""),
    "Two-Tone Inversion Umbrella": dict(sup="Brand It Inc", fob=None, miles=None, made="Not listed", lead="4 business days",
                                        carton=(50, 54, 27, 12, 14), est="",
                                        note="Price includes shipping to one mainland-US location"),
    "Full-Color Slim Can Cooler": dict(sup="WBPromotion", fob=None, miles=None, made="China", lead="4 business days",
                                       carton=(500, 12, 20, 16, 14), est="units, weight, dims",
                                       flag="HIGH: shipping is a REQUIRED quote-on-request charge; likely ships from overseas."),
}

# Freight estimate assumptions (ESTIMATES, not carrier quotes; editable on the Shipping & Tax sheet).
# (band name, from miles, $ base per carton, $ per billable lb)
BANDS = [("Regional (0-300 mi)", 0, 12.00, 0.30),
         ("Mid (301-800 mi)", 301, 14.00, 0.45),
         ("Long (801-1,500 mi)", 801, 16.00, 0.65),
         ("Cross-country (1,501+ mi) or ship point unknown", 1501, 18.00, 0.85)]
MIN_SHIPMENT = 15.00   # minimum freight per product shipment
DIM_DIVISOR = 139      # carrier dimensional-weight divisor (cubic inches per lb)
UNKNOWN_MILES = 99999  # ship point not listed -> priced in the farthest band

# Sales tax defaults (editable on the Shipping & Tax sheet)
TAX_RATE = 0.08        # Harris County (jurisdiction 072): 4% state + 4% local, GA DOR chart effective Oct 1 - Dec 31, 2026
TAX_SRC = "https://dor.georgia.gov/sales-tax-rates-general"
TAX_PDF = "https://dor.georgia.gov/document/document/httpsdorgeorgiagovdocumentdocumentgeneral-rate-chart-effective-october-1-2026/download"
FREIGHT_SRC = "https://dor.georgia.gov/taxes/sales-use-tax/what-subject-sales-and-use-tax"
FREIGHT_RULING = "https://dor.georgia.gov/sites/dor.georgia.gov/files/related_files/document/LATP/Letter%20Ruling/LR%20SUT-2016-04.pdf"
EXEMPT_SRC = "https://dor.georgia.gov/document/form/st-5m-sales-and-use-tax-certificate-exemption/download"
OUR_SHARE = 0.60


# ----------------------------------------------------------------------------------------------------------------
# Python model (used for the Scenarios sheet and to verify the workbook formulas)
# ----------------------------------------------------------------------------------------------------------------
def r2(v):
    return round(v + 1e-9, 2)


def line(n, q):
    """(client total, our cost) for product n at quantity q, same rules as the Order Builder."""
    d = DATA[n]
    tier = [t for t in d["tiers"] if t[0] <= q][-1]
    run = d["run"]
    rp, rc = (run[max(k for k in run if k <= q)] if isinstance(run, dict) else run)
    return q * (r2(tier[1]) + rp) + d["setup"][0], q * (tier[2] + rc) + d["setup"][1]


def freight_est(n, q):
    """Estimated freight for product n at quantity q (same formula as the Shipping & Tax sheet)."""
    if q <= 0:
        return 0.0
    units, wt, L, W, H = SHIP[n]["carton"]
    cartons = math.ceil(q / units)
    billable = max(q / units * wt, cartons * L * W * H / DIM_DIVISOR)
    miles = SHIP[n]["miles"] if SHIP[n]["miles"] is not None else UNKNOWN_MILES
    _, _, base, per_lb = [bd for bd in BANDS if bd[1] <= miles][-1]
    return round(max(MIN_SHIPMENT, cartons * base + billable * per_lb), 2)


def model(qtys, rate=TAX_RATE, freight_taxable=True, exempt=False, markup=0.0, share=OUR_SHARE):
    merch = sum(line(n, q)[0] for n, q in qtys.items() if q)
    cost = sum(line(n, q)[1] for n, q in qtys.items() if q)
    fcost = sum(freight_est(n, q) for n, q in qtys.items() if q)
    fclient = sum(round(freight_est(n, q) * (1 + markup), 2) for n, q in qtys.items() if q)
    tax = 0.0 if exempt else round(rate * (merch + (fclient if freight_taxable else 0)), 2)
    grand = merch + fclient + tax
    profit = (merch - cost) + (fclient - fcost)
    return dict(merch=merch, cost=cost, freight_cost=fcost, freight_client=fclient, tax=tax, grand=grand,
                remaining=BUDGET - grand, profit=profit, ours=profit * share, partner=profit * (1 - share),
                pieces=sum(q for q in qtys.values() if q), products=sum(1 for q in qtys.values() if q))


# ----------------------------------------------------------------------------------------------------------------
# Workbook helpers
# ----------------------------------------------------------------------------------------------------------------
def header(ws, row, labels, widths=None):
    for i, text in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=text)
        c.font, c.fill = H_FONT, H_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 32
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[col(i)].width = w


def section(ws, row, text, ncols):
    for c in range(1, ncols + 1):
        ws.cell(row=row, column=c).fill = SEC_FILL
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = Font(bold=True, color=NAVY)


def note(ws, row, column, text):
    c = ws.cell(row=row, column=column, value=text)
    c.font = NOTE
    return c


def printable(ws, title_rows=None, landscape=True):
    ws.page_setup.orientation = "landscape" if landscape else "portrait"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.gridLines = False
    ws.page_margins.left = ws.page_margins.right = 0.4
    if title_rows:
        ws.print_title_rows = title_rows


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


def likely_gap(a):
    """Likely extra client-price fees from the audit: true cost incl. likely fees minus the PDF total (never negative)."""
    hi, pdf = a.get("true_cost_with_likely"), a.get("pdf_total")
    if isinstance(hi, (int, float)) and isinstance(pdf, (int, float)):
        return r2(max(0.0, hi - pdf))
    return 0.0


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
    missing = [n for n in names if n not in SHIP or n not in DATA or n not in PRES_ID]
    assert not missing, f"no shipping/price data for {missing}"
    unknown_pkg = [n for n in b.PACKAGE if n not in names]
    assert not unknown_pkg, f"PACKAGE has products not in PRODUCTS: {unknown_pkg}"
    N = len(names)

    # Fixed cell addresses shared between sheets ------------------------------------------------------------
    OB, SH, DBS = "'Order Builder'!", "'Shipping & Tax'!", "Dashboard!"
    ob_first, ob_last = 2, 1 + N
    ob_tot = ob_last + 2
    sh_first = 5
    sh_last = sh_first + N - 1
    sh_tot = sh_last + 2
    # Shipping & Tax assumption block rows
    a_title = sh_tot + 3
    a_hdr = a_title + 2
    a_band0 = a_hdr + 1
    a_bandN = a_band0 + len(BANDS) - 1
    a_min = a_bandN + 2
    a_dim = a_min + 1
    t_title = a_dim + 3
    t_rate, t_exempt, t_ftax = t_title + 2, t_title + 3, t_title + 4
    RATE, EXEMPT, FTAX = f"{SH}$C${t_rate}", f"{SH}$C${t_exempt}", f"{SH}$C${t_ftax}"
    BAND_MIN = f"{SH}$B${a_band0}:$B${a_bandN}"
    BAND_NAME = f"{SH}$A${a_band0}:$A${a_bandN}"
    BAND_BASE = f"{SH}$C${a_band0}:$C${a_bandN}"
    BAND_LB = f"{SH}$D${a_band0}:$D${a_bandN}"
    MINF, DIMD = f"{SH}$C${a_min}", f"{SH}$C${a_dim}"
    # Dashboard inputs
    D_BUDGET, D_LIKELY, D_PASS, D_LRATIO, D_MARKUP, D_SHARE = (f"{DBS}$B${r}" for r in (5, 6, 7, 8, 9, 10))

    yn = lambda: DataValidation(type="list", formula1='"Y,N"', allow_blank=False)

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
    note(tw, N + 3, 1, "Prices are ESP+ catalog prices (what the client pays, rounded to the cent as ESP+ presents them); "
         "costs are what we pay the supplier. Unused tier slots repeat the last tier at qty 1,000,000,000.")
    printable(tw, "1:1")

    def rng(r, block):  # block 0=qty 1=price 2=cost 3=run price 4=run cost
        a = 2 + block * NTIER
        return f"'Price Tiers'!${col(a)}${r}:${col(a + NTIER - 1)}${r}"

    # ---------------- Order Builder ----------------
    ob = wb.create_sheet("Order Builder", 0)
    cols = ["Product", "Include? (Y/N)", "Qty", "Min qty", "Client price each", "Run charge each", "Setup (client)",
            "Client merchandise total", "Our cost each", "Our run cost each", "Setup (our cost)", "Our merchandise cost",
            "Gross profit (merch.)", "Margin %", "Profit per piece",
            "Likely fees (client $, from audit)", "Likely fees billed to client", "Likely fees (our cost)",
            "Freight allocated (client)", "Sales tax allocated", "CLIENT ALL-IN", "Line profit (all-in)",
            "Likely extra fees (audit detail)", "Unknowns to confirm", "Deal rating (1-5)"]
    header(ob, 1, cols, [34, 9, 9, 8, 10, 10, 10, 13, 10, 10, 10, 13, 12, 8, 9, 11, 11, 11, 12, 11, 13, 12, 46, 46, 8])
    v_ob = yn()
    ob.add_data_validation(v_ob)
    for i, n in enumerate(names):
        r, tr, sr = ob_first + i, 2 + i, sh_first + i
        q = b.PACKAGE.get(n, 0)
        p = next(p for p in b.PRODUCTS if p["name"] == n)
        minq = b.shown_tiers(p)[0][0]
        a = audit.get(PRES_ID[n], {})
        cc = a.get("charges_classified", {}) if isinstance(a.get("charges_classified"), dict) else {}
        likely = fee_text(cc.get("b_required_missing")) + ("; " if cc.get("b_required_missing") and cc.get("c_likely_optional") else "") \
            + fee_text(cc.get("c_likely_optional"))
        inc = f'$B{r}="Y"'
        vals = {
            1: n, 2: "Y" if q else "N", 3: q or minq, 4: f"='Price Tiers'!B{tr}",
            5: f'=IF({inc},IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,1)}),0),0)',
            6: f'=IF({inc},IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,3)}),0),0)',
            7: f"=IF({inc},'Price Tiers'!{col(2 + 5 * NTIER)}{tr},0)",
            8: f"=IF({inc},$C{r}*($E{r}+$F{r})+$G{r},0)",
            9: f'=IF({inc},IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,2)}),0),0)',
            10: f'=IF({inc},IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,4)}),0),0)',
            11: f"=IF({inc},'Price Tiers'!{col(3 + 5 * NTIER)}{tr},0)",
            12: f"=IF({inc},$C{r}*($I{r}+$J{r})+$K{r},0)",
            13: f"=$H{r}-$L{r}",
            14: f"=IF($H{r}>0,$M{r}/$H{r},0)",
            15: f"=IF(AND({inc},$C{r}>0),$M{r}/$C{r},0)",
            16: likely_gap(a),
            17: f'=IF(AND({inc},{D_LIKELY}="Y",{D_PASS}="Y"),$P{r},0)',
            18: f'=IF(AND({inc},{D_LIKELY}="Y"),ROUND($P{r}*{D_LRATIO},2),0)',
            19: f"={SH}$U${sr}",
            20: f'=IF({EXEMPT}="Y",0,{RATE}*($H{r}+$Q{r}+IF({FTAX}="Y",$S{r},0)))',
            21: f"=$H{r}+$Q{r}+$S{r}+$T{r}",
            22: f"=$M{r}+($Q{r}-$R{r})+($S{r}-{SH}$T${sr})",
            23: likely or "None found", 24: "; ".join(map(str, a.get("unknowns", []))) or "", 25: a.get("deal_rating", ""),
        }
        for c, v in vals.items():
            cell = ob.cell(row=r, column=c, value=v)
            cell.border = THIN
            if c in (5, 6, 7, 8, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22):
                cell.number_format = MONEY
            elif c in (9, 10):
                cell.number_format = MONEY4
            elif c == 14:
                cell.number_format = PCT
            elif c in (3, 4):
                cell.number_format = INT
            if c in (23, 24):
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for c in (2, 3, 16):
            ob.cell(row=r, column=c).fill = IN_FILL
        ob.cell(row=r, column=21).font = Font(bold=True)
        v_ob.add(f"B{r}")
    ob.conditional_formatting.add(f"A{ob_first}:A{ob_last}", FormulaRule(formula=[f'$B{ob_first}="Y"'], fill=PKG_FILL, font=Font(bold=True)))
    ob.conditional_formatting.add(f"C{ob_first}:C{ob_last}", FormulaRule(formula=[f'AND($B{ob_first}="Y",$C{ob_first}<$D{ob_first})'],
                                                                        fill=RED_FILL))
    ob.cell(row=ob_tot, column=1, value="TOTAL (included items)").font = Font(bold=True)
    tot_cols = {3: f'=SUMIF(B{ob_first}:B{ob_last},"Y",C{ob_first}:C{ob_last})',
                14: f"=IF(H{ob_tot}>0,M{ob_tot}/H{ob_tot},0)"}
    for c in (8, 12, 13, 17, 18, 19, 20, 21, 22):
        tot_cols[c] = f"=SUM({col(c)}{ob_first}:{col(c)}{ob_last})"
    for c, f in tot_cols.items():
        cell = ob.cell(row=ob_tot, column=c, value=f)
        cell.font = Font(bold=True)
        cell.border = TOP
        cell.number_format = PCT if c == 14 else (INT if c == 3 else MONEY)
    ob.cell(row=ob_tot, column=1).border = TOP
    ob.cell(row=ob_tot + 1, column=1, value="Client all-in total (merchandise + likely fees + freight + sales tax)").font = Font(bold=True)
    c = ob.cell(row=ob_tot + 1, column=21, value=f"=U{ob_tot}")
    c.number_format, c.font = MONEY, Font(bold=True, color=NAVY)
    note(ob, ob_tot + 3, 1, "Yellow cells are inputs. Set Include to Y/N and type any quantity; prices follow the supplier's price "
         "breaks. A red Qty means it is below that item's minimum.")
    note(ob, ob_tot + 4, 1, "Freight comes from the Shipping & Tax sheet (estimate, or the quoted amount once entered there). Sales tax "
         "is allocated per line at the rate and Y/N settings on the Shipping & Tax sheet.")
    note(ob, ob_tot + 5, 1, "Likely fees (from the fee audit, at the audited quantity) only count when Dashboard B6 = Y. "
         "Edit the yellow amount if a supplier confirms a different figure.")
    ob.freeze_panes = "B2"
    printable(ob, "1:1")

    # ---------------- Shipping & Tax ----------------
    sh = wb.create_sheet("Shipping & Tax", 1)
    sh["A1"] = "Shipping & Sales Tax"
    sh["A1"].font = Font(bold=True, size=14, color=NAVY)
    sh["A2"] = (f"Ship-to: {SHIP_TO}. Carton data from ESP+ product shipping attributes ({b.DATE}). "
                f"Freight figures are ESTIMATES until a quote is entered in column S. Assumptions and sales tax inputs are "
                f"below the table (rows {a_title}-{t_title + 20}).")
    sh["A2"].font = NOTE
    sh_cols = ["Product", "Supplier", "FOB / ship-from (ESP+)", "Approx. miles to Hamilton, GA", "Distance band",
               "Country of origin", "Production time", "Units per carton", "Carton weight (lb)", "Carton L (in)",
               "Carton W (in)", "Carton H (in)", "Carton data source", "Qty ordered", "Cartons needed",
               "Ship weight (lb)", "Billable weight (lb, incl. dim.)", "Estimated freight", "QUOTED freight (enter)",
               "Freight cost to us", "Freight billed to client", "Freight basis", "Import / lead-time flag"]
    header(sh, 4, sh_cols, [32, 22, 26, 10, 22, 16, 18, 9, 9, 8, 8, 8, 22, 9, 9, 10, 11, 11, 11, 11, 11, 10, 60])
    for i, n in enumerate(names):
        r, obr = sh_first + i, ob_first + i
        s = SHIP[n]
        units, wt, L, W, H = s["carton"]
        src = "ESP+" if not s["est"] else f"ESTIMATE ({s['est']}) - not in ESP+"
        if s.get("note"):
            src += f"; {s['note']}"
        flags = []
        if s.get("flag"):
            flags.append(s["flag"])
        elif s["fob"] is None and s["made"].startswith("China"):
            flags.append("Imported (China) and no US ship point in ESP+: confirm it ships from US stock, ship-from city and transit time.")
        elif s["fob"] is None:
            flags.append("No ship point in ESP+: confirm ship-from city (priced in the farthest band until then).")
        elif s["made"].startswith("China"):
            flags.append("Imported (China), ships from a US warehouse: confirm stock on hand.")
        lead_days = [int(x) for x in "".join(ch if ch.isdigit() else " " for ch in s["lead"]).split()]
        if lead_days and max(lead_days) >= 10:
            flags.append(f"Longer lead time ({s['lead']}) plus transit.")
        miles_ref = f"IF(ISNUMBER($D{r}),$D{r},{UNKNOWN_MILES})"
        vals = {
            1: n, 2: s["sup"], 3: s["fob"] or "Not listed in ESP+", 4: s["miles"],
            5: f"=LOOKUP({miles_ref},{BAND_MIN},{BAND_NAME})",
            6: s["made"], 7: s["lead"], 8: units, 9: wt, 10: L, 11: W, 12: H, 13: src,
            14: f'=IF({OB}$B${obr}="Y",{OB}$C${obr},0)',
            15: f"=IF(AND($N{r}>0,$H{r}>0),ROUNDUP($N{r}/$H{r},0),0)",
            16: f"=IF($O{r}>0,$N{r}/$H{r}*$I{r},0)",
            17: f"=IF($O{r}>0,MAX($P{r},$O{r}*$J{r}*$K{r}*$L{r}/{DIMD}),0)",
            18: f"=IF($O{r}=0,0,ROUND(MAX({MINF},$O{r}*LOOKUP({miles_ref},{BAND_MIN},{BAND_BASE})"
                f"+$Q{r}*LOOKUP({miles_ref},{BAND_MIN},{BAND_LB})),2))",
            19: None,
            20: f"=IF($O{r}=0,0,IF(ISNUMBER($S{r}),$S{r},$R{r}))",
            21: f"=ROUND($T{r}*(1+{D_MARKUP}),2)",
            22: f'=IF($O{r}=0,"",IF(ISNUMBER($S{r}),"Quoted","Estimate"))',
            23: " ".join(flags),
        }
        for c, v in vals.items():
            cell = sh.cell(row=r, column=c, value=v)
            cell.border = THIN
            if c in (18, 19, 20, 21):
                cell.number_format = MONEY
            elif c in (9, 16, 17):
                cell.number_format = '#,##0.0'
            elif c in (4, 8, 14, 15):
                cell.number_format = INT
            elif c in (10, 11, 12):
                cell.number_format = '0.0'
            if c in (3, 7, 13, 23):
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for c in (4, 8, 9, 10, 11, 12, 19):
            sh.cell(row=r, column=c).fill = IN_FILL
        if s["est"]:
            sh.cell(row=r, column=13).fill = EST_FILL
        if s.get("flag") or (s["fob"] is None and s["made"].startswith("China")):
            sh.cell(row=r, column=23).font = Font(color="9C2B2B", bold=bool(s.get("flag")))
    sh.conditional_formatting.add(f"A{sh_first}:A{sh_last}", FormulaRule(formula=[f"$N{sh_first}>0"], fill=PKG_FILL, font=Font(bold=True)))
    sh.conditional_formatting.add(f"V{sh_first}:V{sh_last}", CellIsRule(operator="equal", formula=['"Quoted"'], fill=GREEN_FILL))
    sh.conditional_formatting.add(f"V{sh_first}:V{sh_last}", CellIsRule(operator="equal", formula=['"Estimate"'], fill=AMBER_FILL))
    sh.cell(row=sh_tot, column=1, value="TOTAL (included items)").font = Font(bold=True)
    for c in (14, 15, 16, 17, 18, 20, 21):
        cell = sh.cell(row=sh_tot, column=c, value=f"=SUM({col(c)}{sh_first}:{col(c)}{sh_last})")
        cell.font, cell.border = Font(bold=True), TOP
        cell.number_format = MONEY if c >= 18 else ('#,##0.0' if c in (16, 17) else INT)
    sh.cell(row=sh_tot, column=22, value=f'=COUNTIF(V{sh_first}:V{sh_last},"Quoted")&" quoted / "&COUNTIF(V{sh_first}:V{sh_last},"Estimate")&" est."').font = Font(bold=True)

    # Freight assumptions
    section(sh, a_title, "FREIGHT ASSUMPTIONS — ESTIMATES ONLY (edit the yellow cells; replace with supplier quotes in column S)", 7)
    note(sh, a_title + 1, 1, "Rough ground-parcel rates to a commercial address, not carrier quotes. Estimated freight per product = "
         "MAX(minimum, cartons x base per carton + billable lb x rate per lb). Billable lb = the larger of actual weight and "
         "dimensional weight (L x W x H / divisor per carton). Unknown ship points are priced in the farthest band.")
    for j, t in enumerate(["Distance band", "From miles", "Base $ per carton", "$ per billable lb"], 1):
        c = sh.cell(row=a_hdr, column=j, value=t)
        c.font, c.fill = H_FONT, H_FILL
    for k, (nm, frm, base, per_lb) in enumerate(BANDS):
        r = a_band0 + k
        sh.cell(row=r, column=1, value=nm).border = THIN
        for j, (v, fmt) in enumerate(((frm, INT), (base, MONEY), (per_lb, MONEY)), 2):
            c = sh.cell(row=r, column=j, value=v)
            c.number_format, c.fill, c.border = fmt, IN_FILL, THIN
    sh.cell(row=a_min, column=1, value="Minimum freight per product shipment")
    c = sh.cell(row=a_min, column=3, value=MIN_SHIPMENT)
    c.number_format, c.fill = MONEY, IN_FILL
    sh.cell(row=a_dim, column=1, value="Dimensional-weight divisor (cu in per lb)")
    c = sh.cell(row=a_dim, column=3, value=DIM_DIVISOR)
    c.fill = IN_FILL
    note(sh, a_dim, 4, "139 = UPS/FedEx daily-rate divisor. Freight markup to the client is set on the Dashboard (default 0% = pass-through at cost).")

    # Sales tax
    section(sh, t_title, "SALES TAX (applies to what the CLIENT pays; we collect and remit it — it is not profit)", 7)
    note(sh, t_title + 1, 1, "Ship-to determines the rate (Georgia sourcing is destination-based for delivered goods).")
    tax_rows = [
        (t_rate, "Combined sales tax rate — Hamilton, GA 31811 / Harris County", TAX_RATE, PCT,
         "4% Georgia state + 4% local (Harris County, jurisdiction code 072: LOST, ESPLOST, SPLOST, TSPLOST). "
         "GA DOR General Rate Chart effective Oct 1 - Dec 31, 2026. Hamilton has no separate city rate on the chart."),
        (t_exempt, "Client is tax-exempt? (Y/N)", "N", None,
         "Default N. Georgia Power is an investor-owned utility (Southern Company subsidiary), not a government or "
         "nonprofit; Georgia has no general sales-tax exemption for utilities buying promotional merchandise (utility-related "
         "exemptions found cover energy used in manufacturing/agriculture, ST-5M). Set to Y ONLY if Georgia Power gives us a "
         "valid Georgia exemption certificate (e.g. ST-5) for this purchase."),
        (t_ftax, "Freight / delivery charges taxable? (Y/N)", "Y", None,
         "Default Y. GA DOR: charges by the seller necessary to complete the sale (incl. delivery) are part of the taxable sales "
         "price, even when stated separately (O.C.G.A. 48-8-2 'sales price', DOR Letter Ruling SUT-2016-04). Freight is generally "
         "not taxable only if the buyer pays the carrier directly. Confirm with our accountant."),
    ]
    v_sh = yn()
    sh.add_data_validation(v_sh)
    for r, label, val, fmt, why in tax_rows:
        sh.cell(row=r, column=1, value=label).font = Font(bold=True)
        c = sh.cell(row=r, column=3, value=val)
        c.fill = IN_FILL
        if fmt:
            c.number_format = fmt
        else:
            v_sh.add(c.coordinate)
            c.alignment = Alignment(horizontal="center")
        n_ = note(sh, r, 4, why)
        n_.alignment = Alignment(wrap_text=True, vertical="top")
        sh.merge_cells(start_row=r, start_column=4, end_row=r, end_column=13)
        sh.row_dimensions[r].height = 48
    srow = t_ftax + 2
    sh.cell(row=srow, column=1, value="Sources").font = Font(bold=True)
    sources = [
        ("GA DOR — Sales tax rates (General Rate Chart, Oct 1 - Dec 31, 2026; Harris = 8%)", TAX_SRC),
        ("GA DOR — General Rate Chart PDF effective Oct 1, 2026", TAX_PDF),
        ("GA DOR — What is subject to sales and use tax (delivery charges example)", FREIGHT_SRC),
        ("GA DOR — Letter Ruling LR SUT-2016-04 (delivery charges part of sales price)", FREIGHT_RULING),
        ("GA DOR — Form ST-5M (utility exemption is for energy used in manufacturing, not merchandise)", EXEMPT_SRC),
        ("Avalara rate lookup, Harris County GA: 8% = 4% state + 3% county + 1% TSPLOST (cross-check)",
         "https://www.avalara.com/us/en/taxrates/state-rates/georgia/counties/harris.html"),
    ]
    for k, (label, url) in enumerate(sources, 1):
        c = sh.cell(row=srow + k, column=1, value=label)
        c.font = NOTE
        u = sh.cell(row=srow + k, column=4, value=url)
        u.hyperlink, u.font = url, Font(color="1F5FA8", underline="single", size=9)
    note(sh, srow + len(sources) + 2, 1, "Open question: confirm we (the seller) are registered to collect Georgia sales tax, or whether "
         "the client self-accrues use tax. Research notes are guidance, not tax advice.")
    sh.freeze_panes = "B5"
    printable(sh, "4:4")

    # ---------------- Dashboard ----------------
    db = wb.create_sheet("Dashboard", 0)
    for k, w in {"A": 46, "B": 18, "C": 70}.items():
        db.column_dimensions[k].width = w
    db["A1"] = "Georgia Power — Deal Dashboard"
    db["A1"].font = Font(bold=True, size=16, color=NAVY)
    db["A2"] = (f"Prices and costs from ESP+ (Ga power order presentation), {b.DATE}. Yellow cells are inputs; quantities are set on "
                f"Order Builder, freight and sales tax on Shipping & Tax.")
    db["A2"].font = NOTE
    obt = lambda c: f"={OB}{c}{ob_tot}"
    tax_link = f"={RATE}"
    rows = {
        4: ("INPUTS",),
        5: ("Client budget", BUDGET, MONEY, True, "Georgia Power's total budget (all-in: merchandise, freight and sales tax)"),
        6: ("Include likely / hidden fees from the audit? (Y/N)", "N", None, True,
            "Proofs, PMS matches, handling etc. found in the fee audit but not in the PDF prices"),
        7: ("Pass likely fees through to the client? (Y/N)", "Y", None, True, "N = we absorb them (cuts our profit)"),
        8: ("Our cost of likely fees (% of client price)", 0.80, PCT, True, "Supplier fees are usually discounted ~20% to us"),
        9: ("Freight markup to client", 0.0, PCT, True, "0% = freight passed through at cost"),
        10: ("Our share of profit", OUR_SHARE, PCT, True, "Partner gets the rest"),
        11: ("Sales tax rate (set on Shipping & Tax)", tax_link, PCT, False, "Hamilton, GA 31811 / Harris County"),
        12: ("Client tax-exempt? (set on Shipping & Tax)", f"={EXEMPT}", None, False, ""),
        13: ("Freight taxable? (set on Shipping & Tax)", f"={FTAX}", None, False, ""),
        15: ("WHAT THE CLIENT PAYS",),
        16: ("Merchandise (items, setup, run charges)", obt("H"), MONEY, False, "Matches the client PDF prices"),
        17: ("Likely extra fees", obt("Q"), MONEY, False, "Only when B6 = Y and B7 = Y"),
        18: ("Freight / shipping", obt("S"), MONEY, False, "Estimated, or quoted where entered on Shipping & Tax"),
        19: ("Sales tax", f"=ROUND({OB}T{ob_tot},2)", MONEY, False, "Rate x (merchandise + fees + freight if taxable); 0 if exempt"),
        20: ("CLIENT GRAND TOTAL", "=B16+B17+B18+B19", MONEY, False, "What Georgia Power pays, all-in"),
        21: ("Budget remaining", "=B5-B20", MONEY, False, "Budget − grand total. Negative = over budget"),
        22: ("Budget health", '=IF(B21<0,"OVER BUDGET",IF(B21<0.05*B5,"TIGHT (under 5% left)","UNDER BUDGET"))', None, False,
             "Green = under budget, amber = within 5% of budget, red = over"),
        24: ("WHAT WE PAY",),
        25: ("Supplier cost (merchandise)", obt("L"), MONEY, False, "What we pay suppliers for the items"),
        26: ("Likely fees (our cost)", obt("R"), MONEY, False, "Only when B6 = Y"),
        27: ("Freight (our cost)", f"={SH}T{sh_tot}", MONEY, False, "Estimated or quoted freight"),
        28: ("TOTAL OUR COST", "=B25+B26+B27", MONEY, False, "Excludes sales tax (collected from the client and remitted)"),
        30: ("WHAT WE MAKE",),
        31: ("Profit on merchandise", "=B16-B25", MONEY, False, ""),
        32: ("Profit on likely fees", "=B17-B26", MONEY, False, "Negative when we absorb fees"),
        33: ("Profit on freight (markup)", "=B18-B27", MONEY, False, "0 when freight is passed through at cost"),
        34: ("GROSS PROFIT", "=B31+B32+B33", MONEY, False, "Client pre-tax total − our total cost"),
        35: ("Gross margin (on client pre-tax total)", "=IF(B16+B17+B18>0,B34/(B16+B17+B18),0)", PCT, False, ""),
        36: ("Merchandise margin", "=IF(B16>0,B31/B16,0)", PCT, False, ""),
        37: ("Our profit", "=B34*B10", MONEY, False, "Gross profit x our share"),
        38: ("Partner's profit", "=B34*(1-B10)", MONEY, False, "Gross profit x partner share"),
        40: ("VOLUME",),
        41: ("Pieces ordered", obt("C"), INT, False, ""),
        42: ("Products included", f'=COUNTIF({OB}B{ob_first}:B{ob_last},"Y")', INT, False, ""),
        43: ("Freight status", f"={SH}V{sh_tot}", None, False, "Products with a freight quote vs. still estimated"),
        44: ("Est. cartons / ship weight", f'={SH}O{sh_tot}&" cartons, "&ROUND({SH}P{sh_tot},0)&" lb"', None, False, ""),
    }
    v_db = yn()
    db.add_data_validation(v_db)
    for r, spec in rows.items():
        if len(spec) == 1:
            section(db, r, spec[0], 3)
            continue
        label, val, fmt, is_input, why = spec
        big = label.isupper() or label in ("GROSS PROFIT",)
        db.cell(row=r, column=1, value=label).font = Font(bold=big or not is_input)
        c = db.cell(row=r, column=2, value=val)
        if fmt:
            c.number_format = fmt
        if is_input:
            c.fill = IN_FILL
            if fmt is None:
                v_db.add(c.coordinate)
        c.alignment = Alignment(horizontal="right")
        if big:
            c.font = Font(bold=True, size=12, color=NAVY)
            for cc in (1, 2):
                db.cell(row=r, column=cc).border = TOP
        note(db, r, 3, why)
        if not big:
            for cc in (1, 2, 3):
                db.cell(row=r, column=cc).border = THIN
    db.conditional_formatting.add("B21", CellIsRule(operator="lessThan", formula=["0"], fill=RED_FILL))
    db.conditional_formatting.add("B22", FormulaRule(formula=["$B$21<0"], fill=RED_FILL, font=Font(bold=True, color="9C2B2B")))
    db.conditional_formatting.add("B22", FormulaRule(formula=["AND($B$21>=0,$B$21<0.05*$B$5)"], fill=AMBER_FILL, font=Font(bold=True, color="7A5A00")))
    db.conditional_formatting.add("B22", FormulaRule(formula=["$B$21>=0.05*$B$5"], fill=GREEN_FILL, font=Font(bold=True, color="1E6B34")))
    note(db, 46, 1, "Freight is an ESTIMATE until supplier quotes are entered on Shipping & Tax (column S). Sales tax is collected "
         "from the client and remitted to Georgia; it is not income.")
    note(db, 47, 1, "Profit split defaults to 60% ours / 40% partner. Change B10 if the split runs the other way.")
    printable(db, landscape=False)

    # ---------------- Scenarios (snapshot values) ----------------
    sc = wb.create_sheet("Scenarios", 3)
    sc["A1"] = "Scenarios — snapshot values"
    sc["A1"].font = Font(bold=True, size=14, color=NAVY)
    note(sc, 2, 1, f"Computed in Python when this workbook was built ({b.DATE}); these do NOT recalculate. Assumptions: sales tax "
         f"{TAX_RATE:.0%} on merchandise + freight, client not exempt, freight = the Shipping & Tax ESTIMATE passed through at cost, "
         f"likely audit fees excluded, profit split {OUR_SHARE:.0%} ours. Same price rules as Order Builder (client unit price rounded to cents).")
    pkg = {n: q for n, q in b.PACKAGE.items() if q}

    def with_(**changes):
        d = dict(pkg)
        d.update(changes)
        return d
    scen = [
        ("A", "Current package", "As in the client PDF (build_pricing.PACKAGE)", dict(pkg)),
        ("B", "+ First aid kits, coozies to 1,500", "Package + 100 Deluxe First Aid Event Kits; Collapsible Can Cooler raised to 1,500",
         with_(**{"Deluxe First Aid Event Kit": 100, "Collapsible Can Cooler": 1500})),
        ("C", "+ Men's golf caps", "Package + 48 Men's Relaxed Golf Caps", with_(**{"Men's Relaxed Golf Cap": 48})),
        ("D", "Coozies 1,500 + flashlights 200", "Package with Collapsible Can Cooler at 1,500 and 3-LED Mini Flashlight at 200",
         with_(**{"Collapsible Can Cooler": 1500, "3-LED Mini Flashlight": 200})),
    ]
    sc_cols = ["", "Scenario", "What changes", "Pieces", "Products", "Client merchandise", "Est. freight", "Sales tax",
               "Client grand total", "Budget remaining", "Our cost (suppliers + freight)", "Gross profit",
               f"Our {OUR_SHARE:.0%} share", f"Partner {1 - OUR_SHARE:.0%}", "Budget check"]
    header(sc, 4, sc_cols, [4, 30, 52, 9, 9, 13, 11, 11, 14, 13, 14, 12, 12, 12, 16])
    scen_results = {}
    for k, (key, title, desc, q) in enumerate(scen):
        r = 5 + k
        m = model(q)
        scen_results[key] = m
        check = "OVER BUDGET" if m["remaining"] < 0 else ("TIGHT" if m["remaining"] < 0.05 * BUDGET else "Under budget")
        vals = [key, title, desc, m["pieces"], m["products"], r2(m["merch"]), r2(m["freight_client"]), r2(m["tax"]),
                r2(m["grand"]), r2(m["remaining"]), r2(m["cost"] + m["freight_cost"]), r2(m["profit"]), r2(m["ours"]),
                r2(m["partner"]), check]
        for j, v in enumerate(vals, 1):
            c = sc.cell(row=r, column=j, value=v)
            c.border = THIN
            c.alignment = Alignment(wrap_text=j == 3, vertical="top")
            if j in (4, 5):
                c.number_format = INT
            elif 6 <= j <= 14:
                c.number_format = MONEY
        sc.cell(row=r, column=15).fill = RED_FILL if check == "OVER BUDGET" else (AMBER_FILL if check == "TIGHT" else GREEN_FILL)
        sc.cell(row=r, column=9).font = Font(bold=True)
    r = 5 + len(scen) + 1
    sc.cell(row=r, column=2, value="Quantities used").font = Font(bold=True, color=NAVY)
    all_names = [n for n in names if any(s[3].get(n) for s in scen)]
    for j, (key, *_rest) in enumerate(scen):
        c = sc.cell(row=r + 1, column=4 + j, value=f"Scenario {key}")
        c.font, c.fill = H_FONT, H_FILL
    sc.cell(row=r + 1, column=2, value="Product").font = Font(bold=True)
    for i, n in enumerate(all_names):
        sc.cell(row=r + 2 + i, column=2, value=n).border = THIN
        for j, s in enumerate(scen):
            c = sc.cell(row=r + 2 + i, column=4 + j, value=s[3].get(n) or "")
            c.number_format, c.border = INT, THIN
    note(sc, r + 3 + len(all_names), 2, "To try a scenario live, set Include / Qty on Order Builder; the Dashboard recalculates.")
    sc.freeze_panes = "C5"
    printable(sc, "4:4")

    # ---------------- Margin Ranking ----------------
    mr = wb.create_sheet("Margin Ranking")
    header(mr, 1, ["Rank", "Product", "Qty priced", "Client total", "Our cost", "Gross profit", "Margin %", "Product margin",
                   "Setup margin", "In package?"], [6, 34, 10, 13, 13, 13, 10, 12, 12, 11])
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
    note(mr, len(ranked) + 3, 2, "Priced at the package quantity if in the package, otherwise at the item's minimum. "
         "Margin includes setup and run charges; excludes freight and sales tax. Snapshot values.")
    mr.freeze_panes = "C2"
    printable(mr, "1:1")

    # ---------------- Fee Audit ----------------
    fa = wb.create_sheet("Fee Audit")
    header(fa, 1, ["Product", "Supplier", "Qty audited", "PDF total", "True cost (required)", "True cost (incl. likely)",
                   "Gap vs PDF", "Required fees missing from PDF", "Likely extra fees", "Unknown / quote-on-request",
                   "Rating", "Why"], [34, 18, 10, 12, 13, 13, 11, 40, 40, 44, 7, 50])
    for i, n in enumerate(names, 2):
        a = audit.get(PRES_ID[n], {})
        cc = a.get("charges_classified", {}) if isinstance(a.get("charges_classified"), dict) else {}
        qty = a.get("qty") or a.get("quantity") or b.PACKAGE.get(n) or b.shown_tiers(next(p for p in b.PRODUCTS if p["name"] == n))[0][0]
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
            elif j == 3:
                cell.number_format = INT
    note(fa, N + 3, 1, "Client-price fees found in ESP+ charges that the PDF prices leave out. The 'Gap vs PDF' (floored at $0) "
         "pre-fills the Likely fees column on Order Builder; include it via Dashboard B6.")
    fa.freeze_panes = "B2"
    printable(fa, "1:1")

    # ---------------- Supplier Questions ----------------
    sq = wb.create_sheet("Supplier Questions")
    header(sq, 1, ["Product", "Question to confirm before ordering", "Answer", "Done?"], [34, 90, 40, 8])
    v_sq = yn()
    sq.add_data_validation(v_sq)
    r = 2
    for n in names:
        if n not in b.PACKAGE:
            continue
        s = SHIP[n]
        qs = [f"Freight: quote ground shipping for {b.PACKAGE[n]:,} pcs to {SHIP_TO}; confirm ship-from city, carton count/weight "
              f"and production + transit time to in-hands date."]
        if s.get("flag") or s["fob"] is None:
            qs.append("Ship point not in ESP+ (made in " + s["made"] + "): confirm it ships from US stock, not a direct import.")
        qs += [str(u) for u in audit.get(PRES_ID[n], {}).get("unknowns", [])]
        for u in qs:
            sq.cell(row=r, column=1, value=n).alignment = Alignment(vertical="top")
            sq.cell(row=r, column=2, value=u).alignment = Alignment(wrap_text=True, vertical="top")
            sq.cell(row=r, column=3).fill = IN_FILL
            sq.cell(row=r, column=4).fill = IN_FILL
            v_sq.add(f"D{r}")
            for cc in (1, 2, 3, 4):
                sq.cell(row=r, column=cc).border = THIN
            r += 1
    note(sq, r + 1, 1, "Package items only. Freight is not priced in ESP+ for any product; enter quotes on Shipping & Tax column S.")
    sq.freeze_panes = "B2"
    printable(sq, "1:1")

    wb.save(OUT)
    print(f"wrote {OUT.name}: sheets {wb.sheetnames}")
    a = scen_results["A"]
    print("Scenario A (current package): merch ${merch:,.2f}  freight ${freight_client:,.2f}  tax ${tax:,.2f}  grand ${grand:,.2f}  "
          "profit ${profit:,.2f}".format(**a))
    return scen_results


if __name__ == "__main__":
    build()
