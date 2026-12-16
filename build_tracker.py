#!/usr/bin/env python3
"""Builds the Georgia Power deal tracker spreadsheet (Georgia-Power-Deal-Tracker.xlsx).

Live workbook: change Include / Qty on the Order Builder sheet and every price, cost, freight, sales tax, budget,
profit and profit-split figure recalculates. Prices and costs come from price_cost.py (read from ESP+), required proofs
from build_pricing.PRODUCTS, the fee audit from audit/group_*.json, carton / ship-from data from ESP+ (SHIP below), the
per-item freight study from strategy/freight_estimates*.json (freight_estimates.py; zero, one or all files may exist) and
the starting quantities from build_pricing.PACKAGE (the client PDF's recommended package). Products and their order
are the client PDF's (build_pricing.client_products), so every sheet matches the PDF line for line.

Freight scenario (Dashboard B14): Cheapest option (default) / Low / Expected / High; the all-in at every level is shown
side by side with a hard-cap flag (client total must stay under $8,000). Sales tax: ZIP 31904, Muscogee County, 9%.

Re-run: <venv python> build_tracker.py   (builds, verifies every formula with pycel against the Python model, and copies
the workbook to ~/Downloads/"Georgia Power - Deal Tracker.xlsx" when verification passes; --no-copy to skip the copy).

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
import freight_estimates as fe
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
PRICE = '"$"#,##0.00#'  # catalog price: $13.15, or $0.964 when ESP+ lists a tenth of a cent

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
           "Two-Tone Inversion Umbrella": 504089481, "Full-Color Slim Can Cooler": 504089283,
           "Neoprene Slim Can Cooler": 0}  # a second price grid of the collapsible cooler (504088777); 0 = no separate audit

SHIP_TO = "Georgia Power, Columbus, GA 31904 (Muscogee County / Columbus consolidated government)"

# Shipping data read from ESP+ (presentation "Ga power order", product Shipping/Production attributes) on Oct 14, 2026.
# fob: ESP+ "FOB/Shipping Point" (None = not listed). miles: approximate road miles from the FOB to Columbus, GA 31904
# (our estimate; None = unknown ship point, priced in the farthest band). carton: (units per carton, carton lb, L, W, H in).
# freight_included: the supplier's price includes shipping to one mainland-US location (freight = $0 unless quoted).
# est: carton fields NOT in ESP+ that we estimated (listed so the sheet can mark them). made: country of origin.
SHIP = {
    "Collapsible Can Cooler": dict(sup="WBPromotion", fob=None, miles=None, made="China", lead="4 business days",
                                   carton=(500, 15, 20, 16, 14), est="units, weight, dims",
                                   flag="HIGH: no US ship point in ESP+; shipping is a REQUIRED quote-on-request charge with 2/4/7-day "
                                        "options, which suggests it ships from overseas. Get a freight quote and in-hands date before committing."),
    "Men's Relaxed Golf Cap": dict(sup="Direct Caps", fob="Norcross, GA 30071 (also Gardena, CA; Arlington, TX)", miles=120,
                                   made="China", lead="1-3 days blank; 7-10 days decorated", carton=(144, 28, 30, 9, 19), est=""),
    "Women's Ponytail Cap": dict(sup="Flyer Sourcing Inc", fob=None, miles=None, made="Not listed", lead="5-7 business days",
                                 carton=(100, 16.5, 18, 16, 18), est=""),
    "16 ft Locking Tape Measure": dict(sup="Gold Bond", fob="Hixson, TN 37343", miles=215, made="Not listed",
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
                                        lead="7-9 business days", carton=(25, 34, 32, 14, 10), est="",
                                        flag="1-COLOR ONLY: ESP+ shows Full Color Process = No (price is a 1-color imprint). "
                                             "Not usable where the client needs a full-color logo."),
    "Two-Tone Inversion Umbrella": dict(sup="Brand It Inc", fob=None, miles=None, made="Not listed", lead="4 business days",
                                        carton=(50, 54, 27, 12, 14), est="",
                                        note="Price includes shipping to one mainland-US location", freight_included=True),
    "Neoprene Slim Can Cooler": dict(sup="WBPromotion", fob=None, miles=None, made="China", lead="4 business days",
                                     carton=(250, 16, 20, 16, 14), est="units, weight, dims"),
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

# Sales tax defaults (editable on the Shipping & Tax sheet). Georgia sources delivered goods to the delivery location.
TAX_RATE = 0.09        # ZIP 31904 = Columbus / Muscogee County (jurisdiction 106): 4% state + 5% local, GA DOR chart eff. Oct 1, 2026
TAX_SRC = "https://dor.georgia.gov/sales-tax-rates-general"
TAX_PDF = "https://dor.georgia.gov/document/document/httpsdorgeorgiagovdocumentdocumentgeneral-rate-chart-effective-october-1-2026/download"
TAX_ZIP_CHECK = "https://www.avalara.com/us/en/taxrates/state-rates/zip/31904.html"
FREIGHT_SRC = "https://dor.georgia.gov/taxes/sales-use-tax/what-subject-sales-and-use-tax"
FREIGHT_RULING = "https://dor.georgia.gov/sites/dor.georgia.gov/files/related_files/document/LATP/Letter%20Ruling/LR%20SUT-2016-04.pdf"
EXEMPT_SRC = "https://dor.georgia.gov/document/form/st-5m-sales-and-use-tax-certificate-exemption/download"
OUR_SHARE = 0.60

# The tracker's default order (Order Builder Include / Qty) is ALWAYS the client PDF's recommended package.
RECOMMENDED = dict(b.PACKAGE)
# Breathing room: the package is sized to land just under this all-in target at Cheapest-option freight.
TARGET = BUDGET   # the package stays under $8,000 all-in at Expected freight
# Required proof charges (client price from build_pricing.PRODUCTS "proof"; our cost confirmed in the fee audit).
PROOF_COST = {"Collapsible Can Cooler": 10.00, "Neoprene Slim Can Cooler": 10.00, "Leatherman® Rev": 10.00}
# Fee risks NOT in the totals (shown on Fee Audit / Order Builder so they are not forgotten).
FEE_RISK = {
    "Mobile Office Pencil Case": "Full-color logo: Gemline multi-color setup $110 + $1.25/pc run charge (ESP+), both in the "
                                 "totals. Confirm the multi-color run charge is a single $1.25/pc, not per extra color.",
}

# Supplier questions for the package, answered where ESP+ (product pages, Oct 14) or the supplier's published policy
# settles them. Status: "Answered", "Confirm on PO" or "Decision needed".
SUPPLIER_QA = [
    ("Collapsible Can Cooler", "Shipping cost?",
     "WBPromotion's published policy: free 4-7 day shipping within the US (wbpromotion.com/shipping-delivery-policy); "
     "insurance may be added. Tracker: $0 at Cheapest, study estimate at the other levels.", "Confirm on PO"),
    ("Collapsible Can Cooler", "Which price grid and fees?",
     "Full color (dye-sublimated) on a solid-color foam background, 12 oz: $0.964 at 1,000-2,499. $50 setup + $20 required "
     "virtual proof, both in the totals. Black is a PMS background color.", "Answered"),
    ("Neoprene Slim Can Cooler", "Black with the full-color logo?",
     "Yes. ESP+ WBPromotion KZ98409-FullM grid 'Neoprene Can Coolers - Full Color Imprint with Solid Color Background Slim "
     "12oz': $2.098 at 500-999, solid (PMS) background = black. $50 setup + $20 required virtual proof, both in the totals. "
     "(The First Stage slim was dropped: it prints one color only.)", "Answered"),
    ("Neoprene Slim Can Cooler", "Shipping cost?",
     "Same WBPromotion free 4-7 day US shipping policy as the collapsible coolers; the tracker uses the 2-carton study "
     "estimate ($116 Expected) until quoted.", "Confirm on PO"),
    ("Two-Tone Inversion Umbrella", "Shipping cost?",
     "Included: ESP+ 'Price Includes: 1 Color 1 Side 1 Location Imprint and shipping to one location mainland in US'.",
     "Answered"),
    ("Two-Tone Inversion Umbrella", "Full-color charges?",
     "Full Color Process = Yes. $80 full-color setup per order (in the totals); no per-piece run charge listed.", "Answered"),
    ("Two-Tone Inversion Umbrella", "Are the six mockup colors available?",
     "Yes. ESP+ colors: Brown, Light Blue, Yellow, Orange, Red, Purple, Pink, Royal Blue, Gray, Burgundy. Offered: Red, "
     "Royal Blue, Gray, Orange, Yellow, Purple. Brand It does not accept credit cards: pay by check/ACH.", "Answered"),
    ("Large Canvas Boat Tote", "Full-color charges?",
     "$50 full-color setup per order (in the totals); no per-piece run charge listed. Virtual proof and art free. "
     "3.8% surcharge if paid by credit card: pay by check/ACH.", "Answered"),
    ("Large Canvas Boat Tote", "Shipping cost?",
     "Not included. 20 per case, 33 lb, 35 x 17 x 13 in: 25 totes ship in 2 cases. Ship-from not listed; freight is the "
     "study estimate.", "Confirm on PO"),
    ("Mobile Office Pencil Case", "Enough stock? (closeout)",
     "Closeout; ESP+ shows 169 available, need 75. Order soon. Ships from Lawrence, MA 01843; 100 per carton, 18 lb "
     "(one carton). 2.99% surcharge if paid by credit card.", "Confirm on PO"),
    ("Mobile Office Pencil Case", "Full-color logo?", FEE_RISK["Mobile Office Pencil Case"], "Confirm on PO"),
    ("3-LED Mini Flashlight", "Shipping and imprint?",
     "Ships from Los Angeles, CA 90801; 500 per case, 28.66 lb (100 pcs is about 6 lb, one box). Laser engraved, one "
     "location 0.9 x 0.6 in, matching the mockups; no setup charge listed.", "Confirm on PO"),
    ("Leatherman® Rev", "Shipping and fees?",
     "Laser engraving $70 setup + $12.50 required paper proof, both in the totals. Freight is the study estimate.",
     "Confirm on PO"),
    ("Stainless Steel Cup", "Shipping and fees?",
     "$50 silkscreen setup in the totals. Freight is the study estimate; ship-from not listed in ESP+.", "Confirm on PO"),
    ("Tres-Chic Metal Stylus Pen", "Setup and laser type?",
     "No setup charge in ESP+; standard laser engraving (not Laser Max, +$0.20 each). Freight is the study estimate.",
     "Confirm on PO"),
]


def proof(n):
    """(client, our cost) of the supplier's required proof charge for product n."""
    client = next((p.get("proof", 0) for p in b.PRODUCTS if p["name"] == n), 0) or 0
    return client, (PROOF_COST.get(n, client) if client else 0)


# Per-item freight study (strategy/freight_estimates*.json); products without one fall back to the band model.
FREIGHT, FREIGHT_LOG = fe.load([p["name"] for p in b.PRODUCTS], {n: s["carton"][0] for n, s in SHIP.items()},
                               ids={v: k for k, v in PRES_ID.items()})
LEVELS = fe.LEVELS            # cheapest (default), low, expected, high
LEVEL_LABEL = fe.LEVEL_LABEL  # "Cheapest option", "Low", "Expected", "High" (also the Dashboard B14 choices)
DEFAULT_LEVEL = "expected"   # quote and size the package at Expected freight (conservative: room for freight error)


def included(n):
    """Supplier price includes shipping: freight $0 at every level."""
    return n in fe.INCLUDED or bool(SHIP[n].get("freight_included"))


def free_std(n):
    """Supplier's standard US shipping is free: freight $0 at the Cheapest option level."""
    return n in fe.FREE_STANDARD


# ----------------------------------------------------------------------------------------------------------------
# Python model (used for the Scenarios sheet and to verify the workbook formulas)
# ----------------------------------------------------------------------------------------------------------------
def r2(v):
    return round(v + 1e-9, 2)


def r3(v):
    """Catalog price to the tenth of a cent, as ESP+ lists it (same as the client PDF)."""
    return round(v + 1e-9, 3)


def line(n, q):
    """(client total, our cost) for product n at quantity q, same rules as the Order Builder (incl. required proof)."""
    d = DATA[n]
    tier = [t for t in d["tiers"] if t[0] <= q][-1]
    run = d["run"]
    rp, rc = (run[max(k for k in run if k <= q)] if isinstance(run, dict) else run)
    pc, pk = proof(n)
    return r2(q * (r3(tier[1]) + rp)) + d["setup"][0] + pc, q * (tier[2] + rc) + d["setup"][1] + pk


def band_est(n, q):
    """Band-model freight estimate (Expected) for product n at quantity q (same formula as Shipping & Tax column X)."""
    if q <= 0:
        return 0.0
    units, wt, L, W, H = SHIP[n]["carton"]
    cartons = math.ceil(q / units)
    billable = max(q / units * wt, cartons * L * W * H / DIM_DIVISOR)
    miles = SHIP[n]["miles"] if SHIP[n]["miles"] is not None else UNKNOWN_MILES
    _, _, base, per_lb = [bd for bd in BANDS if bd[1] <= miles][-1]
    return round(max(MIN_SHIPMENT, cartons * base + billable * per_lb), 2)


def freight_est(n, q, level=DEFAULT_LEVEL):
    """Freight estimate for product n at quantity q and freight level (Shipping & Tax 'Est. freight' columns)."""
    if q <= 0 or included(n):
        return 0.0
    return fe.item_freight(n, q, level, FREIGHT, band_est(n, q))


def model(qtys, level=DEFAULT_LEVEL, rate=TAX_RATE, freight_taxable=True, exempt=False, markup=0.0, share=OUR_SHARE):
    qtys = {n: q for n, q in qtys.items() if q}
    merch = sum(line(n, q)[0] for n, q in qtys.items())
    cost = sum(line(n, q)[1] for n, q in qtys.items())
    fcost = sum(freight_est(n, q, level) for n, q in qtys.items())
    fclient = sum(round(freight_est(n, q, level) * (1 + markup), 2) for n, q in qtys.items())
    tax = 0.0 if exempt else round(rate * (merch + (fclient if freight_taxable else 0)), 2)
    grand = merch + fclient + tax
    profit = (merch - cost) + (fclient - fcost)
    return dict(merch=merch, cost=cost, freight_cost=fcost, freight_client=fclient, tax=tax, grand=grand,
                remaining=BUDGET - grand, profit=profit, ours=profit * share, partner=profit * (1 - share),
                pieces=sum(qtys.values()), products=len(qtys))


def model3(qtys, **kw):
    """model() at every freight level (cheapest, low, expected, high)."""
    return {lv: model(qtys, level=lv, **kw) for lv in LEVELS}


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


def likely_gap(a, n=None):
    """Likely extra client-price fees from the audit: true cost incl. likely fees minus the PDF total, less the required
    proof that the merchandise total now includes (never negative)."""
    hi, pdf = a.get("true_cost_with_likely"), a.get("pdf_total")
    if isinstance(hi, (int, float)) and isinstance(pdf, (int, float)):
        return r2(max(0.0, hi - pdf - (proof(n)[0] if n else 0)))
    return 0.0


def tier_row(name):
    """Tier quantities, prices, costs, run prices, run costs, padded to NTIER."""
    d = DATA[name]
    tiers = list(d["tiers"])
    run = d["run"]
    rows = []
    for lo, price, cost in tiers:
        rp, rc = (run[max(k for k in run if k <= lo)] if isinstance(run, dict) else run)
        rows.append((lo, r3(price), cost, rp, rc))
    while len(rows) < NTIER:
        last = rows[-1]
        rows.append((BIG,) + last[1:])
    return rows[:NTIER]


def build():
    wb = Workbook()
    audit = audit_by_id()
    names = [p["name"] for p in b.client_products()]   # same products, same order as the client PDF
    missing = [n for n in names if n not in SHIP or n not in DATA or n not in PRES_ID]
    assert not missing, f"no shipping/price data for {missing}"
    unknown_pkg = [n for n in RECOMMENDED if n not in names]
    assert not unknown_pkg, f"package has products not in the client PDF: {unknown_pkg}"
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
    a_f = {lv: a_dim + 2 + k for k, lv in enumerate(LEVELS)}  # band-model factor per freight scenario
    t_title = a_f["high"] + 3
    t_rate, t_exempt, t_ftax = t_title + 2, t_title + 3, t_title + 4
    RATE, EXEMPT, FTAX = f"{SH}$C${t_rate}", f"{SH}$C${t_exempt}", f"{SH}$C${t_ftax}"
    BAND_MIN = f"{SH}$B${a_band0}:$B${a_bandN}"
    BAND_NAME = f"{SH}$A${a_band0}:$A${a_bandN}"
    BAND_BASE = f"{SH}$C${a_band0}:$C${a_bandN}"
    BAND_LB = f"{SH}$D${a_band0}:$D${a_bandN}"
    MINF, DIMD = f"{SH}$C${a_min}", f"{SH}$C${a_dim}"
    FACT = {lv: f"{SH}$C${a_f[lv]}" for lv in LEVELS}
    # Dashboard inputs
    D_BUDGET, D_LIKELY, D_PASS, D_LRATIO, D_MARKUP, D_SHARE = (f"{DBS}$B${r}" for r in (5, 6, 7, 8, 9, 10))
    D_FSCEN = f"{DBS}$B$14"  # freight scenario: Cheapest option (default) / Low / Expected / High

    yn = lambda: DataValidation(type="list", formula1='"Y,N"', allow_blank=False)

    # ---------------- Price Tiers ----------------
    tw = wb.active
    tw.title = "Price Tiers"
    labels = ["Product"] + [f"Qty {i}" for i in range(1, NTIER + 1)] + [f"Price {i}" for i in range(1, NTIER + 1)] \
        + [f"Cost {i}" for i in range(1, NTIER + 1)] + [f"Run price {i}" for i in range(1, NTIER + 1)] \
        + [f"Run cost {i}" for i in range(1, NTIER + 1)] + ["Setup price", "Setup cost", "Decoration",
                                                           "Required proof (client)", "Required proof (our cost)"]
    header(tw, 1, labels, [34] + [9] * (5 * NTIER) + [11, 11, 36, 11, 11])
    for r, n in enumerate(names, 2):
        rows = tier_row(n)
        tw.cell(row=r, column=1, value=n)
        for i, (lo, price, cost, rp, rc) in enumerate(rows):
            tw.cell(row=r, column=2 + i, value=lo).number_format = INT
            tw.cell(row=r, column=2 + NTIER + i, value=price).number_format = PRICE
            tw.cell(row=r, column=2 + 2 * NTIER + i, value=cost).number_format = MONEY4
            tw.cell(row=r, column=2 + 3 * NTIER + i, value=rp).number_format = MONEY
            tw.cell(row=r, column=2 + 4 * NTIER + i, value=rc).number_format = MONEY4
        d = DATA[n]
        tw.cell(row=r, column=2 + 5 * NTIER, value=d["setup"][0]).number_format = MONEY
        tw.cell(row=r, column=3 + 5 * NTIER, value=d["setup"][1]).number_format = MONEY
        tw.cell(row=r, column=4 + 5 * NTIER, value=d["deco"])
        for j, v in enumerate(proof(n)):
            tw.cell(row=r, column=5 + 5 * NTIER + j, value=v).number_format = MONEY
    tw.freeze_panes = "B2"
    note(tw, N + 3, 1, "Prices are ESP+ catalog prices (what the client pays, rounded to the cent as ESP+ presents them); "
         "costs are what we pay the supplier. Unused tier slots repeat the last tier at qty 1,000,000,000. Required proof charges "
         "(fee audit) are one-time fees added to setup on Order Builder.")
    printable(tw, "1:1")

    def rng(r, block):  # block 0=qty 1=price 2=cost 3=run price 4=run cost
        a = 2 + block * NTIER
        return f"'Price Tiers'!${col(a)}${r}:${col(a + NTIER - 1)}${r}"

    # ---------------- Order Builder ----------------
    ob = wb.create_sheet("Order Builder", 0)
    cols = ["Product", "Include? (Y/N)", "Qty", "Min qty", "Client price each", "Run charge each", "Setup + required proof (client)",
            "Client merchandise total", "Our cost each", "Our run cost each", "Setup + required proof (our cost)", "Our merchandise cost",
            "Gross profit (merch.)", "Margin %", "Profit per piece",
            "Likely fees (client $, from audit)", "Likely fees billed to client", "Likely fees (our cost)",
            "Freight allocated (client)", "Sales tax allocated", "CLIENT ALL-IN", "Line profit (all-in)",
            "Likely extra fees (audit detail)", "Unknowns to confirm", "Deal rating (1-5)"]
    header(ob, 1, cols, [34, 9, 9, 8, 10, 10, 10, 13, 10, 10, 10, 13, 12, 8, 9, 11, 11, 11, 12, 11, 13, 12, 46, 46, 8])
    v_ob = yn()
    ob.add_data_validation(v_ob)
    for i, n in enumerate(names):
        r, tr, sr = ob_first + i, 2 + i, sh_first + i
        q = RECOMMENDED.get(n, 0)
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
            7: f"=IF({inc},'Price Tiers'!{col(2 + 5 * NTIER)}{tr}+'Price Tiers'!{col(5 + 5 * NTIER)}{tr},0)",
            8: f"=IF({inc},ROUND($C{r}*($E{r}+$F{r})+1E-9,2)+$G{r},0)",
            9: f'=IF({inc},IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,2)}),0),0)',
            10: f'=IF({inc},IFERROR(LOOKUP($C{r},{rng(tr,0)},{rng(tr,4)}),0),0)',
            11: f"=IF({inc},'Price Tiers'!{col(3 + 5 * NTIER)}{tr}+'Price Tiers'!{col(6 + 5 * NTIER)}{tr},0)",
            12: f"=IF({inc},$C{r}*($I{r}+$J{r})+$K{r},0)",
            13: f"=$H{r}-$L{r}",
            14: f"=IF($H{r}>0,$M{r}/$H{r},0)",
            15: f"=IF(AND({inc},$C{r}>0),$M{r}/$C{r},0)",
            16: likely_gap(a, n),
            17: f'=IF(AND({inc},{D_LIKELY}="Y",{D_PASS}="Y"),$P{r},0)',
            18: f'=IF(AND({inc},{D_LIKELY}="Y"),ROUND($P{r}*{D_LRATIO},2),0)',
            19: f"={SH}$U${sr}",
            20: f'=IF({EXEMPT}="Y",0,{RATE}*($H{r}+$Q{r}+IF({FTAX}="Y",$S{r},0)))',
            21: f"=$H{r}+$Q{r}+$S{r}+$T{r}",
            22: f"=$M{r}+($Q{r}-$R{r})+($S{r}-{SH}$T${sr})",
            23: likely or "None found",
            24: "; ".join(([FEE_RISK[n]] if n in FEE_RISK else []) + list(map(str, a.get("unknowns", [])))) or "",
            25: a.get("deal_rating", ""),
        }
        for c, v in vals.items():
            cell = ob.cell(row=r, column=c, value=v)
            cell.border = THIN
            if c == 5:
                cell.number_format = PRICE
            elif c in (6, 7, 8, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22):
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
    note(ob, ob_tot + 4, 1, "Freight comes from the Shipping & Tax sheet at the Dashboard freight scenario (B14: Low / Expected / "
         "High), or the quoted amount once entered there. Sales tax is allocated per line at the rate and Y/N settings on Shipping & Tax.")
    note(ob, ob_tot + 5, 1, "Likely fees (from the fee audit, at the audited quantity, less the required proof already in "
         "setup) only count when Dashboard B6 = Y. Edit the yellow amount if a supplier confirms a different figure.")
    note(ob, ob_tot + 6, 1, "Default Include / Qty = the recommended package in the client PDF; products are listed in the "
         "same order as the PDF. Change Include / Qty to try a mix (the Dashboard recalculates).")
    ob.freeze_panes = "B2"
    printable(ob, "1:1")

    # ---------------- Shipping & Tax ----------------
    sh = wb.create_sheet("Shipping & Tax", 1)
    sh["A1"] = "Shipping & Sales Tax"
    sh["A1"].font = Font(bold=True, size=14, color=NAVY)
    sh["A2"] = (f"Ship-to: {SHIP_TO}. Carton data from ESP+ product shipping attributes ({b.DATE}). Freight figures are "
                f"ESTIMATES until a quote is entered in column S: the per-item freight study (columns AK-AV) where one exists, "
                f"otherwise the band model (column X). The Dashboard freight scenario (B14) picks Cheapest option (default) / "
                f"Low / Expected / High. Cheapest option = $0 where shipping is included or free standard shipping, else Expected. "
                f"Assumptions and sales tax inputs are below the table (rows {a_title}-{t_title + 20}).")
    sh["A2"].font = NOTE
    files = sorted({r["file"] for r in FREIGHT.values()})
    unmatched = [ln for ln in FREIGHT_LOG if "matches no product" in ln or "could not read" in ln]
    sh["A3"] = (f"Freight study loaded: {len(FREIGHT)} products from {', '.join(files)} (built {b.DATE})."
                if FREIGHT else "Freight study: no strategy/freight_estimates*.json files found when built; every row uses the "
                                "band model. Re-run build_tracker.py when the study files arrive.") \
        + (" Not matched: " + " | ".join(unmatched) if unmatched else "")
    sh["A3"].font = Font(italic=True, color="9C2B2B" if unmatched or not FREIGHT else GRAY)
    # Columns 1-23 are the original layout; 24+ add the band model, per-level estimates and the freight study.
    LV = {lv: LEVEL_LABEL[lv].upper() for lv in LEVELS}
    xcols = [("band", "Band-model estimate (Expected)", 11)]
    xcols += [(f"est_{lv}", f"Est. freight {LV[lv]}", 11) for lv in LEVELS]
    xcols += [(f"cost_{lv}", f"Cost to us {LV[lv]} (quote if entered)", 11) for lv in LEVELS]
    xcols += [(f"cli_{lv}", f"Billed to client {LV[lv]}", 11) for lv in LEVELS]
    xcols += [("s_qty", "Study: qty priced", 9), ("s_upc", "Study: units per carton", 9), ("s_ctn", "Study: cartons", 9),
              ("s_lb", "Study: billable lb per carton", 9), ("s_from", "Study: ship-from", 22),
              ("s_low", "Study LOW (at study qty)", 11), ("s_expected", "Study EXPECTED (at study qty)", 11),
              ("s_high", "Study HIGH (at study qty)", 11), ("s_conf", "Study confidence", 11),
              ("s_method", "Study method / notes", 50), ("s_src", "Study sources", 50), ("s_file", "Study file (item as named)", 28),
              ("incl", "Freight included in price? (Y/N: $0 at every level)", 12),
              ("free", "Free standard shipping? (Y/N: $0 at Cheapest option)", 12)]
    X = {k: 24 + i for i, (k, _, _) in enumerate(xcols)}
    XL = {k: col(v) for k, v in X.items()}
    sh_cols = ["Product", "Supplier", "FOB / ship-from (ESP+)", "Approx. miles to Columbus, GA 31904", "Distance band",
               "Country of origin", "Production time", "Units per carton", "Carton weight (lb)", "Carton L (in)",
               "Carton W (in)", "Carton H (in)", "Carton data source", "Qty ordered", "Cartons needed",
               "Ship weight (lb)", "Billable weight (lb, incl. dim.)", "Estimated freight (selected scenario)",
               "QUOTED freight (enter)", "Freight cost to us", "Freight billed to client", "Freight basis",
               "Import / lead-time flag"] + [t for _, t, _ in xcols]
    header(sh, 4, sh_cols, [32, 22, 26, 10, 22, 16, 18, 9, 9, 8, 8, 8, 22, 9, 9, 10, 11, 11, 11, 11, 11, 18, 60]
           + [w for _, _, w in xcols])
    SEL = D_FSCEN
    v_inc = yn()
    sh.add_data_validation(v_inc)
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
        if included(n):
            flags.append("Supplier price includes shipping: freight $0 unless a quote says otherwise. "
                         + fe.INCLUDED.get(n, ""))
        elif free_std(n):
            flags.append("Cheapest option = $0: " + fe.FREE_STANDARD[n] + ". Confirm the 7-day option still meets the in-hands date.")
        elif s["fob"] is None and s["made"].startswith("China") and not s.get("flag"):
            flags.append("Imported (China) and no US ship point in ESP+: confirm it ships from US stock, ship-from city and transit time.")
        elif s["fob"] is None and not s.get("flag"):
            flags.append("No ship point in ESP+: confirm ship-from city (priced in the farthest band until then).")
        elif s["made"].startswith("China") and not s.get("flag"):
            flags.append("Imported (China), ships from a US warehouse: confirm stock on hand.")
        lead_days = [int(x) for x in "".join(ch if ch.isdigit() else " " for ch in s["lead"]).split()]
        if lead_days and max(lead_days) >= 10:
            flags.append(f"Longer lead time ({s['lead']}) plus transit.")
        miles_ref = f"IF(ISNUMBER($D{r}),$D{r},{UNKNOWN_MILES})"
        E = {lv: f"${XL['est_' + lv]}{r}" for lv in LEVELS}
        sel_f = f'IF({SEL}="{LEVEL_LABEL["cheapest"]}",{E["cheapest"]},IF({SEL}="Low",{E["low"]},IF({SEL}="High",{E["high"]},{E["expected"]})))'
        vals = {
            1: n, 2: s["sup"], 3: s["fob"] or "Not listed in ESP+", 4: s["miles"],
            5: f"=LOOKUP({miles_ref},{BAND_MIN},{BAND_NAME})",
            6: s["made"], 7: s["lead"], 8: units, 9: wt, 10: L, 11: W, 12: H, 13: src,
            14: f'=IF({OB}$B${obr}="Y",{OB}$C${obr},0)',
            15: f"=IF(AND($N{r}>0,$H{r}>0),ROUNDUP($N{r}/$H{r},0),0)",
            16: f"=IF($O{r}>0,$N{r}/$H{r}*$I{r},0)",
            17: f"=IF($O{r}>0,MAX($P{r},$O{r}*$J{r}*$K{r}*$L{r}/{DIMD}),0)",
            18: "=" + sel_f,
            19: None,
            20: f"=IF($O{r}=0,0,IF(ISNUMBER($S{r}),$S{r},$R{r}))",
            21: f"=ROUND($T{r}*(1+{D_MARKUP}),2)",
            22: f'=IF($O{r}=0,"",IF(ISNUMBER($S{r}),"Quoted",IF(${XL["incl"]}{r}="Y","Included in price",'
                f'IF(AND({SEL}="{LEVEL_LABEL["cheapest"]}",${XL["free"]}{r}="Y"),"Free standard shipping",'
                f'IF(ISNUMBER(${XL["s_expected"]}{r}),"Freight study ("&{SEL}&")","Band model ("&{SEL}&")")))))',
            23: " ".join(flags),
            X["band"]: f"=IF($O{r}=0,0,ROUND(MAX({MINF},$O{r}*LOOKUP({miles_ref},{BAND_MIN},{BAND_BASE})"
                       f"+$Q{r}*LOOKUP({miles_ref},{BAND_MIN},{BAND_LB})),2))",
            X["incl"]: "Y" if included(n) else "N",
            X["free"]: "Y" if free_std(n) else "N",
        }
        for lv in LEVELS:
            sc = f"${XL['s_' + ('expected' if lv == 'cheapest' else lv)]}{r}"
            zero = f'$O{r}=0,${XL["incl"]}{r}="Y"' + (f',${XL["free"]}{r}="Y"' if lv == "cheapest" else "")
            vals[X["est_" + lv]] = (f'=IF(OR({zero}),0,IF(ISNUMBER({sc}),'
                                    f'IF(AND(ISNUMBER(${XL["s_qty"]}{r}),$N{r}=${XL["s_qty"]}{r}),{sc},'
                                    f'ROUND({sc}*ROUNDUP($N{r}/${XL["s_upc"]}{r},0)/${XL["s_ctn"]}{r}+1E-9,2)),'
                                    f'ROUND(${XL["band"]}{r}*{FACT[lv]}+1E-9,2)))')  # +1E-9 = same half-cent rule as r2()
            vals[X["cost_" + lv]] = f"=IF($O{r}=0,0,IF(ISNUMBER($S{r}),$S{r},{E[lv]}))"
            vals[X["cli_" + lv]] = f"=ROUND(${XL['cost_' + lv]}{r}*(1+{D_MARKUP}),2)"
        st = FREIGHT.get(n)
        if st:
            detail = f"{st['cartons']:g} ctn x {st['units_per_carton']:g}/ctn" + \
                (f", {st['billable_lb']:g} billable lb/ctn" if st["billable_lb"] else "")
            vals.update({X["s_qty"]: st["qty"], X["s_upc"]: st["units_per_carton"], X["s_ctn"]: st["cartons"],
                         X["s_lb"]: st["billable_lb"], X["s_from"]: st["ship_from"], X["s_low"]: st["low"],
                         X["s_expected"]: st["expected"], X["s_high"]: st["high"], X["s_conf"]: st["confidence"],
                         X["s_method"]: "; ".join(x for x in (st["method"], detail, st["notes"]) if x),
                         X["s_src"]: st["sources"], X["s_file"]: f"{st['file']} ({st['item']})"})
        money_cols = {18, 19, 20, 21, X["band"], X["s_low"], X["s_expected"], X["s_high"]} | \
            {X[f"{k}_{lv}"] for k in ("est", "cost", "cli") for lv in LEVELS}
        for c, v in vals.items():
            cell = sh.cell(row=r, column=c, value=v)
            cell.border = THIN
            if c in money_cols:
                cell.number_format = MONEY
            elif c in (9, 16, 17, X["s_lb"]):
                cell.number_format = '#,##0.0'
            elif c in (4, 8, 14, 15, X["s_qty"], X["s_upc"], X["s_ctn"]):
                cell.number_format = INT
            elif c in (10, 11, 12):
                cell.number_format = '0.0'
            if c in (3, 7, 13, 23, X["s_from"], X["s_method"], X["s_src"], X["s_file"]):
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        for c in (4, 8, 9, 10, 11, 12, 19, X["incl"], X["free"]):
            sh.cell(row=r, column=c).fill = IN_FILL
        if st:
            for c in range(X["s_qty"], X["s_high"] + 1):
                sh.cell(row=r, column=c).fill = IN_FILL
        for k in ("incl", "free"):
            sh.cell(row=r, column=X[k]).alignment = Alignment(horizontal="center")
            v_inc.add(f"{XL[k]}{r}")
        if s["est"]:
            sh.cell(row=r, column=13).fill = EST_FILL
        if s.get("flag") or (s["fob"] is None and s["made"].startswith("China") and not (included(n) or free_std(n))):
            sh.cell(row=r, column=23).font = Font(color="9C2B2B", bold=bool(s.get("flag")))
    sh.conditional_formatting.add(f"A{sh_first}:A{sh_last}", FormulaRule(formula=[f"$N{sh_first}>0"], fill=PKG_FILL, font=Font(bold=True)))
    sh.conditional_formatting.add(f"V{sh_first}:V{sh_last}", FormulaRule(
        formula=[f'OR($V{sh_first}="Quoted",$V{sh_first}="Included in price",$V{sh_first}="Free standard shipping")'], fill=GREEN_FILL))
    sh.conditional_formatting.add(f"V{sh_first}:V{sh_last}", FormulaRule(formula=[f'LEFT($V{sh_first},13)="Freight study"'], fill=PKG_FILL))
    sh.conditional_formatting.add(f"V{sh_first}:V{sh_last}", FormulaRule(formula=[f'LEFT($V{sh_first},10)="Band model"'], fill=AMBER_FILL))
    sh.cell(row=sh_tot, column=1, value="TOTAL (included items)").font = Font(bold=True)
    for c in (14, 15, 16, 17, 18, 20, 21) + tuple(range(X["band"], X["cli_high"] + 1)):
        cell = sh.cell(row=sh_tot, column=c, value=f"=SUM({col(c)}{sh_first}:{col(c)}{sh_last})")
        cell.font, cell.border = Font(bold=True), TOP
        cell.number_format = MONEY if c >= 18 else ('#,##0.0' if c in (16, 17) else INT)
    Vr = f"V{sh_first}:V{sh_last}"
    sh.cell(row=sh_tot, column=22, value=f'=COUNTIF({Vr},"Quoted")&" quoted / "&COUNTIF({Vr},"Freight study*")&" study / "'
                                         f'&COUNTIF({Vr},"Band model*")&" band / "&(COUNTIF({Vr},"Included in price")'
                                         f'+COUNTIF({Vr},"Free standard shipping"))&" $0"').font = Font(bold=True)
    CLI_TOT = {lv: f"{SH}{XL['cli_' + lv]}{sh_tot}" for lv in LEVELS}
    COST_TOT = {lv: f"{SH}{XL['cost_' + lv]}{sh_tot}" for lv in LEVELS}

    # Freight assumptions
    section(sh, a_title, "FREIGHT ASSUMPTIONS — ESTIMATES ONLY (edit the yellow cells; replace with supplier quotes in column S)", 7)
    note(sh, a_title + 1, 1, "Freight study rows: the study's Low / Expected / High, scaled by cartons when the ordered qty differs from the "
         "study qty (x ROUNDUP(qty / units per carton) / study cartons). Band model (no study): rough ground-parcel rates, "
         "MAX(minimum, cartons x base + billable lb x rate), billable lb = larger of actual and dimensional weight; "
         "Low / High = band estimate x the factors below. Unknown ship points are priced in the farthest band.")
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
    for lv in LEVELS:
        sh.cell(row=a_f[lv], column=1, value=f"Band-model factor — {LEVEL_LABEL[lv]} freight scenario")
        c = sh.cell(row=a_f[lv], column=3, value=fe.FALLBACK_FACTOR[lv])
        c.number_format, c.fill = '0.00"x"', IN_FILL
    note(sh, a_f["high"], 4, "Applies only to products without a freight-study estimate. High is deliberately conservative for the $8,000 cap.")

    # Sales tax
    section(sh, t_title, "SALES TAX (applies to what the CLIENT pays; we collect and remit it — it is not profit)", 7)
    note(sh, t_title + 1, 1, "Ship-to determines the rate (Georgia sourcing is destination-based for delivered goods): ZIP 31904 = "
         "Columbus / Muscogee County.")
    tax_rows = [
        (t_rate, "Combined sales tax rate — Columbus, GA 31904 / Muscogee County", TAX_RATE, PCT,
         "4% Georgia state + 5% local (Muscogee County / Columbus consolidated government, jurisdiction code 106: LOST, "
         "ESPLOST, SPLOST, Other (2nd LOST), TSPLOST). GA DOR Sales and Use Tax Rate Chart effective Oct 1, 2026 (Oct 1 - "
         "Dec 31, 2026 quarter). Columbus is consolidated with Muscogee County, so there is no separate city rate."),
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
        ("GA DOR — Sales tax rates (rate charts by quarter)", TAX_SRC),
        ("GA DOR — Sales and Use Tax Rate Chart PDF effective Oct 1, 2026 (106 Muscogee = 9%: L E S O T)", TAX_PDF),
        ("GA DOR — What is subject to sales and use tax (delivery charges example)", FREIGHT_SRC),
        ("GA DOR — Letter Ruling LR SUT-2016-04 (delivery charges part of sales price)", FREIGHT_RULING),
        ("GA DOR — Form ST-5M (utility exemption is for energy used in manufacturing, not merchandise)", EXEMPT_SRC),
        ("Avalara ZIP 31904 rate lookup (cross-check: 9% combined, Columbus / Muscogee County)", TAX_ZIP_CHECK),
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
    for k, w in {"A": 46, "B": 18, "C": 62, "D": 3, "E": 30, "F": 15, "G": 15, "H": 15, "I": 15}.items():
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
        11: ("Sales tax rate (set on Shipping & Tax)", tax_link, PCT, False, "Columbus, GA 31904 / Muscogee County (GA DOR code 106)"),
        12: ("Client tax-exempt? (set on Shipping & Tax)", f"={EXEMPT}", None, False, ""),
        13: ("Freight taxable? (set on Shipping & Tax)", f"={FTAX}", None, False, ""),
        14: ("Freight scenario (Cheapest option / Low / Expected / High)", LEVEL_LABEL[DEFAULT_LEVEL], None, True,
             "Cheapest option (default) = $0 where shipping is included or standard shipping is free, else the study's "
             "Expected (FedEx Ground list + fuel). Low = upside case. Quotes on Shipping & Tax always win."),
        15: ("WHAT THE CLIENT PAYS",),
        16: ("Merchandise (items, setup, run charges)", obt("H"), MONEY, False, "Matches the client PDF prices"),
        17: ("Likely extra fees", obt("Q"), MONEY, False, "Only when B6 = Y and B7 = Y"),
        18: ("Freight / shipping (selected scenario)", obt("S"), MONEY, False, "Estimate at the B14 scenario, or quoted where entered on Shipping & Tax"),
        19: ("Sales tax", f"=ROUND({OB}T{ob_tot},2)", MONEY, False, "Rate x (merchandise + fees + freight if taxable); 0 if exempt"),
        20: ("CLIENT GRAND TOTAL", "=B16+B17+B18+B19", MONEY, False, "What Georgia Power pays, all-in"),
        21: ("Budget remaining", "=B5-B20", MONEY, False, "Budget − grand total. Negative = over budget"),
        22: ("Budget health", '=IF(B21<0,"OVER BUDGET",IF(B21<0.05*B5,"TIGHT (under 5% left)","UNDER BUDGET"))', None, False,
             "Green = under budget, amber = within 5% of budget, red = over"),
        23: ("Hard cap: under budget at all 3 freight levels?", "=F14", None, False,
             "All-in at each freight level side by side in E4:I14. The client total MUST stay under $8,000."),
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
            if fmt is None and r != 14:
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
    v_sc = DataValidation(type="list", formula1='"' + ",".join(LEVEL_LABEL[lv] for lv in LEVELS) + '"', allow_blank=False)
    db.add_data_validation(v_sc)
    v_sc.add("B14")

    # Side by side: all-in at each freight level (independent of the B14 selection)
    NL = len(LEVELS)
    LC = [col(6 + k) for k in range(NL)]          # F, G, H, I
    ALLIN = f"{LC[0]}9:{LC[-1]}9"
    for cc in range(5, 6 + NL):
        db.cell(row=4, column=cc).fill = SEC_FILL
    db.cell(row=4, column=5, value="ALL-IN AT EACH FREIGHT LEVEL (hard cap: under budget)").font = Font(bold=True, color=NAVY)
    for k, lv in enumerate(LEVELS):
        c = db.cell(row=5, column=6 + k, value=LEVEL_LABEL[lv])
        c.font, c.fill, c.alignment = H_FONT, H_FILL, Alignment(horizontal="center", wrap_text=True)
    db.cell(row=5, column=5, value="Freight level").font = Font(bold=True)
    side = [(6, "Merchandise + likely fees", lambda L, lv: "=$B$16+$B$17", MONEY),
            (7, "Freight billed to client", lambda L, lv: f"={CLI_TOT[lv]}", MONEY),
            (8, "Sales tax", lambda L, lv: f'=IF({EXEMPT}="Y",0,ROUND({RATE}*($B$16+$B$17+IF({FTAX}="Y",{L}7,0)),2))', MONEY),
            (9, "CLIENT ALL-IN", lambda L, lv: f"={L}6+{L}7+{L}8", MONEY),
            (10, "Budget remaining (gap to cap)", lambda L, lv: f"=$B$5-{L}9", MONEY),
            (11, "Under budget?", lambda L, lv: f'=IF({L}9<$B$5,"UNDER","OVER")', None),
            (12, "Gross profit", lambda L, lv: f"=$B$31+$B$32+({L}7-{COST_TOT[lv]})", MONEY),
            (13, "Our profit (share in B10)", lambda L, lv: f"={L}12*$B$10", MONEY)]
    for r, label, f, fmt in side:
        db.cell(row=r, column=5, value=label).font = Font(bold=r == 9)
        for k, lv in enumerate(LEVELS):
            L = LC[k]
            c = db.cell(row=r, column=6 + k, value=f(L, lv))
            c.border, c.alignment = (TOP if r == 9 else THIN), Alignment(horizontal="right")
            if fmt:
                c.number_format = fmt
            if r == 9:
                c.font = Font(bold=True, size=12, color=NAVY)
    db.cell(row=14, column=5, value="HARD-CAP FLAG").font = Font(bold=True)
    over = "&".join(f'IF({L}9>=$B$5,"{LEVEL_LABEL[lv]}; ","")' for L, lv in zip(LC, LEVELS))
    db["F14"] = (f'=IF(MAX({ALLIN})>=$B$5,"RED FLAG: all-in at/over budget at: "&LEFT({over},LEN({over})-2),'
                 f'"OK: under budget at every freight level")')
    db["F14"].font = Font(bold=True)
    db["F14"].alignment = Alignment(wrap_text=True, vertical="center")
    db.merge_cells(f"F14:{LC[-1]}14")
    db.row_dimensions[14].height = 30
    note(db, 15, 5, "Cheapest option = the default plan. Low = upside (account discounts); High = risk case (study high, "
         "band model x factor).")
    db.conditional_formatting.add(ALLIN, CellIsRule(operator="greaterThanOrEqual", formula=["$B$5"], fill=RED_FILL,
                                                     font=Font(bold=True, color="9C2B2B")))
    db.conditional_formatting.add(ALLIN, CellIsRule(operator="lessThan", formula=["$B$5"], fill=GREEN_FILL))
    db.conditional_formatting.add(f"F11:{LC[-1]}11", CellIsRule(operator="equal", formula=['"OVER"'], fill=RED_FILL))
    for a_ in ("F14", "B23"):
        db.conditional_formatting.add(a_, FormulaRule(formula=[f"MAX(${LC[0]}$9:${LC[-1]}$9)>=$B$5"], fill=RED_FILL,
                                                      font=Font(bold=True, color="9C2B2B")))
        db.conditional_formatting.add(a_, FormulaRule(formula=[f"MAX(${LC[0]}$9:${LC[-1]}$9)<$B$5"], fill=GREEN_FILL,
                                                      font=Font(bold=True, color="1E6B34")))
    db["B23"].alignment = Alignment(horizontal="left", wrap_text=True)
    db.row_dimensions[23].height = 45

    note(db, 46, 1, "Freight is an ESTIMATE until supplier quotes are entered on Shipping & Tax (column S). Sales tax is collected "
         "from the client and remitted to Georgia; it is not income.")
    note(db, 47, 1, "Profit split defaults to 60% ours / 40% partner. Change B10 if the split runs the other way.")
    printable(db, landscape=True)

    # ---------------- Scenarios (snapshot values) ----------------
    sc = wb.create_sheet("Scenarios", 3)
    sc["A1"] = "Scenarios — snapshot values"
    sc["A1"].font = Font(bold=True, size=14, color=NAVY)
    basis = (f"freight study for {len(FREIGHT)} products ({', '.join(sorted({r['file'] for r in FREIGHT.values()}))}), band model for the rest"
             if FREIGHT else "band model for every product (no freight study files when built)")
    note(sc, 2, 1, f"Computed in Python when this workbook was built ({b.DATE}); these do NOT recalculate. Sales tax "
         f"{TAX_RATE:.0%} (Columbus, GA 31904 / Muscogee County) on merchandise + freight, client not exempt. Merchandise includes "
         f"required proofs (Collapsible Can Cooler $20, Leatherman $12.50). Freight passed through at cost: {basis}; Cheapest option = "
         f"$0 where shipping is included / free standard, else Expected. Likely audit fees excluded; profit split {OUR_SHARE:.0%} ours.")
    COOZ = "Collapsible Can Cooler"

    def fit(pk, level=DEFAULT_LEVEL, cap=TARGET):
        """Re-size the collapsible coozies (steps of 10) so the all-in lands just under cap at the given freight level."""
        pk = dict(pk)
        while model3(pk)[level]["grand"] >= cap and pk[COOZ] > 100:   # 100 = the coozie minimum
            pk[COOZ] -= 10
        while model3({**pk, COOZ: pk[COOZ] + 10})[level]["grand"] < cap:
            pk[COOZ] += 10
        return pk

    def swap(old, new, q):
        d = {k: v for k, v in RECOMMENDED.items() if k != old}
        d[new] = q
        return d

    rec_txt = ", ".join(f"{n} {q:,}" for n, q in RECOMMENDED.items())
    alt = [
        ("HIGH", "High-freight stress test", "Coozies cut toward the 100 minimum to try to stay under at High freight; red = still over",
         fit(RECOMMENDED, "high", BUDGET)),
        ("UMB", "Rebel umbrella instead of Two-Tone", "50 Peerless Rebel Umbrellas replace the Two-Tone; coozies re-sized",
         fit(swap("Two-Tone Inversion Umbrella", "The Rebel Umbrella", 50))),
        ("FL", "200 flashlights", "Flashlights 100 -> 200 (price drops to $1.84); coozies re-sized",
         fit({**RECOMMENDED, "3-LED Mini Flashlight": 200})),
        ("CAP", "Add 48 men's golf caps", "48 Men's Relaxed Golf Caps added; coozies re-sized",
         fit({**RECOMMENDED, "Men's Relaxed Golf Cap": 48})),
        ("CUP", "250 stainless cups", "Cups 125 -> 250 (price drops to $3.13); coozies re-sized",
         fit({**RECOMMENDED, "Stainless Steel Cup": 250})),
    ]
    scen = [("REC", "Recommended package (client PDF)", rec_txt, dict(RECOMMENDED))]
    for key, title, desc, q in alt:
        scen.append((key, title, f"{desc} (coozies {q[COOZ]:,})" if "re-sized" in desc or key == "HIGH" else desc, q))
    LVU = [LEVEL_LABEL[lv] for lv in LEVELS]
    sc_cols = (["", "Scenario", "What changes", "Pieces", "Products", "Client merchandise (incl. proofs)"]
               + [f"Freight {x}" for x in LVU] + [f"ALL-IN @ {x}" for x in LVU]
               + [f"Gap to ${BUDGET:,.0f} @ Cheapest", "Our cost (suppliers + cheapest freight)", "Gross profit",
                  f"Our {OUR_SHARE:.0%} share", f"Partner {1 - OUR_SHARE:.0%}", "Hard-cap check"])
    nl = len(LEVELS)
    header(sc, 4, sc_cols, [7, 30, 52, 9, 9, 13] + [11] * nl + [13] * nl + [12, 14, 12, 12, 12, 26])
    scen_results = {}
    for k, (key, title, desc, q) in enumerate(scen):
        r = 5 + k
        m3 = model3(q)
        m = m3[DEFAULT_LEVEL]
        scen_results[key] = m3
        over = [LEVEL_LABEL[lv] for lv in LEVELS if m3[lv]["grand"] >= BUDGET]
        check = "Under at every level" if not over else ("OVER at: " + ", ".join(over))
        vals = ([key, title, desc, m["pieces"], m["products"], r2(m["merch"])]
                + [r2(m3[lv]["freight_client"]) for lv in LEVELS] + [r2(m3[lv]["grand"]) for lv in LEVELS]
                + [r2(m["remaining"]), r2(m["cost"] + m["freight_cost"]), r2(m["profit"]), r2(m["ours"]), r2(m["partner"]), check])
        for j, v in enumerate(vals, 1):
            c = sc.cell(row=r, column=j, value=v)
            c.border = THIN
            c.alignment = Alignment(wrap_text=j in (2, 3, len(vals)), vertical="top")
            if j in (4, 5):
                c.number_format = INT
            elif 6 <= j < len(vals):
                c.number_format = MONEY
        for k2, lv in enumerate(LEVELS):
            cell = sc.cell(row=r, column=7 + nl + k2)
            cell.fill = RED_FILL if m3[lv]["grand"] >= BUDGET else GREEN_FILL
            cell.font = Font(bold=lv == DEFAULT_LEVEL)
        sc.cell(row=r, column=len(vals)).fill = (GREEN_FILL if not over else
                                                 (RED_FILL if m3[DEFAULT_LEVEL]["grand"] >= BUDGET else AMBER_FILL))
        if key.startswith("REC"):
            sc.cell(row=r, column=2).font = Font(bold=True, color=NAVY)
    r = 5 + len(scen) + 1
    sc.cell(row=r, column=2, value="Quantities used").font = Font(bold=True, color=NAVY)
    all_names = [n for n in names if any(s[3].get(n) for s in scen)]
    for j, (key, *_rest) in enumerate(scen):
        c = sc.cell(row=r + 1, column=4 + j, value=key)
        c.font, c.fill = H_FONT, H_FILL
    sc.cell(row=r + 1, column=2, value="Product").font = Font(bold=True)
    for i, n in enumerate(all_names):
        sc.cell(row=r + 2 + i, column=2, value=n).border = THIN
        for j, s in enumerate(scen):
            c = sc.cell(row=r + 2 + i, column=4 + j, value=s[3].get(n) or "")
            c.number_format, c.border = INT, THIN
    note(sc, r + 3 + len(all_names), 2, "To try a scenario live, set Include / Qty on Order Builder; the Dashboard recalculates. "
         "Hard cap: the client all-in total must stay under $8,000; red = at or over at that freight level.")
    sc.freeze_panes = "C5"
    printable(sc, "4:4")

    # ---------------- Margin Ranking ----------------
    mr = wb.create_sheet("Margin Ranking")
    header(mr, 1, ["Rank", "Product", "Qty priced", "Client total", "Our cost", "Gross profit", "Margin %", "Product margin",
                   "Setup margin", "In recommended?"], [6, 34, 10, 13, 13, 13, 10, 12, 12, 11])
    ranked = []
    for p in b.client_products():
        n = p["name"]
        q = RECOMMENDED.get(n) or b.shown_tiers(p)[0][0]
        pr, c = line(n, q)
        d = DATA[n]
        ranked.append(((pr - c) / pr, n, q, pr, c, 1 - d["tiers"][0][2] / d["tiers"][0][1],
                       (1 - d["setup"][1] / d["setup"][0]) if d["setup"][0] else None))
    for i, (m, n, q, pr, c, pm, sm) in enumerate(sorted(ranked, reverse=True), 2):
        vals = [i - 1, n, q, pr, c, pr - c, m, pm, sm if sm is not None else "no setup", "Yes" if n in RECOMMENDED else ""]
        for j, v in enumerate(vals, 1):
            cell = mr.cell(row=i, column=j, value=v)
            cell.border = THIN
            cell.number_format = {3: INT, 4: MONEY, 5: MONEY, 6: MONEY, 7: PCT, 8: PCT, 9: PCT}.get(j, "General")
    note(mr, len(ranked) + 3, 2, "Priced at the RECOMMENDED quantity if in that package, otherwise at the item's minimum. "
         "Margin includes setup, run charges and required proofs; excludes freight and sales tax. Snapshot values.")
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
        qty = a.get("qty") or a.get("quantity") or RECOMMENDED.get(n) or b.shown_tiers(b.by_name(n))[0][0]
        pdf_now = b.order_total(b.by_name(n), qty)   # what the client PDF charges at the audited quantity today
        vals = [n, a.get("supplier", ""), qty,
                pdf_now, a.get("true_cost_required"), a.get("true_cost_with_likely"),
                r2(max(0.0, (a.get("true_cost_with_likely") or 0) - pdf_now)) if a.get("true_cost_with_likely") else None,
                fee_text(cc.get("b_required_missing")) or "None", fee_text(cc.get("c_likely_optional")) or "None",
                "; ".join(([f"Note: {FEE_RISK[n]}"] if n in FEE_RISK else []) + list(map(str, a.get("unknowns", [])))),
                a.get("deal_rating"), a.get("deal_reason", "")]
        for j, v in enumerate(vals, 1):
            cell = fa.cell(row=i, column=j, value=v)
            cell.border = THIN
            cell.alignment = Alignment(wrap_text=j >= 8, vertical="top")
            if j in (4, 5, 6, 7):
                cell.number_format = MONEY
            elif j == 3:
                cell.number_format = INT
    note(fa, N + 3, 1, "Client-price fees found in ESP+ charges that the PDF prices leave out. The 'Gap vs PDF' (floored at $0) "
         "(less any required proof now included in the merchandise total) pre-fills the Likely fees column on Order Builder; "
         "include it via Dashboard B6. Required proofs (Collapsible Can Cooler $20, Leatherman $12.50) ARE in every total.")
    fa.freeze_panes = "B2"
    printable(fa, "1:1")

    # ---------------- Supplier Questions ----------------
    sq = wb.create_sheet("Supplier Questions")
    header(sq, 1, ["Product", "Question", "Answer (ESP+ / supplier policy, checked " + b.DATE + ")", "Status"], [30, 46, 78, 18])
    status_fill = {"Answered": GREEN_FILL, "Confirm on PO": AMBER_FILL, "Decision needed": RED_FILL}
    r = 2
    for n, qn, ans, st in SUPPLIER_QA:
        assert n in RECOMMENDED, f"supplier question for {n}, which is not in the package"
        for j, v in enumerate((n, qn, ans, st), 1):
            c = sq.cell(row=r, column=j, value=v)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = THIN
        sq.cell(row=r, column=4).fill = status_fill[st]
        sq.cell(row=r, column=4).font = Font(bold=True)
        r += 1
    note(sq, r + 1, 1, "Green = answered from ESP+ or the supplier's published policy. Amber = confirm on the purchase order. "
         "Red = needs your decision before ordering. Enter real freight quotes on Shipping & Tax column S.")
    sq.freeze_panes = "B2"
    printable(sq, "1:1")

    wb.save(OUT)
    print(f"wrote {OUT.name}: sheets {wb.sheetnames}")
    for key in [k for k in scen_results]:
        m3 = scen_results[key]
        print(f"{key:7s} merch ${m3[DEFAULT_LEVEL]['merch']:,.2f}  all-in " + "  ".join(
            f"{LEVEL_LABEL[lv]} ${m3[lv]['grand']:,.2f}" for lv in LEVELS) + f"  profit ${m3[DEFAULT_LEVEL]['profit']:,.2f}")
    return scen_results


def verify(path=OUT):
    """Evaluate every formula with pycel; check no errors and that the Dashboard equals model(RECOMMENDED) at every level."""
    try:
        from openpyxl import load_workbook
        from pycel import ExcelCompiler
    except ImportError:
        print("verify: pycel not installed; skipped")
        return None
    xl = ExcelCompiler(filename=str(path))
    wb = load_workbook(path)
    bad, n = [], 0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    n += 1
                    try:
                        v = xl.evaluate(f"'{ws.title}'!{c.coordinate}")
                    except Exception as e:
                        bad.append((ws.title, c.coordinate, f"EXC {e}"))
                        continue
                    if isinstance(v, str) and v.startswith("#"):
                        bad.append((ws.title, c.coordinate, v))
    print(f"verify: {n} formula cells evaluated, {len(bad)} errors")
    for x in bad[:20]:
        print("   ", x)
    D = lambda a: xl.evaluate(f"Dashboard!{a}")
    ok = not bad
    m3 = model3(RECOMMENDED)
    for lv in LEVELS:
        xl.set_value("Dashboard!B14", LEVEL_LABEL[lv])
        m = m3[lv]
        for k, a in [("merch", "B16"), ("freight_client", "B18"), ("tax", "B19"), ("grand", "B20"), ("remaining", "B21"),
                     ("cost", "B25"), ("freight_cost", "B27"), ("profit", "B34"), ("ours", "B37"), ("partner", "B38"),
                     ("pieces", "B41"), ("products", "B42")]:
            if abs(D(a) - m[k]) >= 0.005:
                ok = False
                print(f"   MISMATCH [{lv}] {k}: excel {D(a)} python {m[k]}")
        side = D(f"{col(6 + LEVELS.index(lv))}9")
        if abs(side - m["grand"]) >= 0.005 or abs(side - D("B20")) >= 0.005:
            ok = False
            print(f"   MISMATCH side-by-side [{lv}]: {side} vs {m['grand']}")
    xl.set_value("Dashboard!B14", LEVEL_LABEL[DEFAULT_LEVEL])
    # The workbook must match the client PDF line for line: products, package lines, shipping, tax and total.
    pdf_names = [p["name"] for p in b.client_products()]
    ob_names = [xl.evaluate(f"'Order Builder'!A{2 + i}") for i in range(len(pdf_names))]
    if ob_names != pdf_names:
        ok = False
        print("   MISMATCH product list vs client PDF")
    for i, n in enumerate(pdf_names):
        if n in RECOMMENDED:
            pdf_line = b.order_total(b.by_name(n), RECOMMENDED[n])
            xl_line = xl.evaluate(f"'Order Builder'!H{2 + i}")
            if abs(pdf_line - xl_line) >= 0.005:
                ok = False
                print(f"   MISMATCH {n}: PDF {pdf_line} vs workbook {xl_line}")
    pdf_spend = sum(b.order_total(b.by_name(n), q) for n, q in RECOMMENDED.items())
    pdf_tax = round(b.TAX_RATE * (pdf_spend + b.EST_FREIGHT) + 1e-9, 2)
    pdf_grand = round(pdf_spend + b.EST_FREIGHT + pdf_tax, 2)
    for label, pdf_v, a in [("merchandise", pdf_spend, "B16"), ("shipping", b.EST_FREIGHT, "B18"), ("tax", pdf_tax, "B19"),
                            ("estimated total", pdf_grand, "B20")]:
        if abs(pdf_v - D(a)) >= 0.005:
            ok = False
            print(f"   MISMATCH PDF {label} {pdf_v} vs Dashboard {a} {D(a)}")
    print(f"verify: client PDF total ${pdf_grand:,.2f} = Dashboard B20 ${D('B20'):,.2f}")
    print(f"verify: Dashboard B23 = {D('B23')!r}")
    print("verify: ALL MATCH (Dashboard = Python model at every freight level)" if ok else "verify: PROBLEMS FOUND")
    return ok


if __name__ == "__main__":
    import shutil
    import sys
    build()
    ok = verify()
    dest = Path.home() / "Downloads" / "Georgia Power - Deal Tracker.xlsx"
    if "--no-copy" in sys.argv:
        pass
    elif ok is False:
        print(f"NOT copied to {dest}: verification failed")
    else:
        shutil.copyfile(OUT, dest)
        print(f"copied to {dest}")
