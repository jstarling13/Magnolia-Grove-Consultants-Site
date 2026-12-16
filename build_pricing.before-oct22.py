#!/usr/bin/env python3
"""Builds the Georgia Power pricing PDF from the ESP+ presentation "Ga power order".

Every product lists its photos as (file stem in ./photos, caption) pairs.
Every product gets the same-size photo panel; one photo fills it, several
are tiled inside it with their captions.
"""
import base64
import html
import mimetypes
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHOTOS = HERE / "photos"
OUT_HTML = HERE / "Georgia-Power-Pricing.html"
OUT_PDF = HERE / "Georgia-Power-Pricing.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CLIENT = "Georgia Power"
PREPARED_BY = "Ben Garcia"
DATE = "October 14, 2026"
BUDGET = "$8,000"
BUDGET_AMOUNT = 8000
CONTACT = ""  # business contact line for the closing "Next steps" block; left off the page while empty

# Sell prices exactly as stored in the ESP+ presentation (rounded to 2 decimals
# on output, matching the presentation's RoundPricesToTwoDecimal setting).
# grids: (row label, [(qty_from, qty_to or 0 for open-ended, price)])
# incl: per grid, (imprint method, one-time setup, run charge each) that the printed total includes.
#       The run charge is a number, or {tier's first quantity: charge} when it changes by quantity.
# proof: a one-time proof charge the supplier requires (fee audit, Oct 14); added to the one-time fees in
#        every total. Likely/optional extras (PMS match, handling, extra colors) stay out of the client PDF.
# setup / run / note / imprint / ref: further ESP+ detail kept for reference (not printed).
# hide: price-break quantities left off the printed table.
PRODUCTS = [
    # Swapped Oct 14 to the WBPromotion foam cooler (KZ98409-FullM) the client's rep added to ESP+: full-color
    # dye-sublimated logo on a solid-color background. Its catalog prices are twice its cost (50% margin).
    # The earlier sleeve (CPN-510819151, $0.83 + $0.95 full-color run charge) is kept out of the PDF.
    dict(name='Collapsible Can Cooler', esp_name="Collapsible Can Cooler Holder", ref="CPN-561612805",
         hide=[200, 2500, 5000, 10000, 25000],
         incl=[("Full color dye-sublimated", 50, 0)],
         proof=20,  # virtual proof, marked "Required" in its ESP+ charge notes
         photos=[("01-can-cooler-white", "White"), ("01-can-cooler-black", "Black"), ("01-can-cooler-clingstones-v2", "Clingstones")],
         summary='Collapsible foam can cooler with a full-color logo; fits 12 oz standard and slim cans.',
         grids=[("", [(100, 199, 1.282), (200, 249, 1.182), (250, 499, 1.092), (500, 999, 0.964), (1000, 2499, 0.964),
                      (2500, 4999, 0.944), (5000, 9999, 0.942), (10000, 24999, 0.942), (25000, 0, 0.79)])],
         setup=[("Full Color Dye-Sublimated Imprint", 50), ("One Color Imprint", 40)],
         run=[],
         colors=["White", "Black", "or any custom color (PMS match)"],
         imprint='2 3/4" H x 3 1/4" W · Both sides'),
    # First Stage slim prints 1 color only (ESP+ Full Color Process = No); replaced Oct 14 by the WB neoprene slim below.
    dict(name='Slim Can Cooler', esp_name="Slim Cooler Pocket Can Coolie", ref="CPN-510819136", client=False,
         hide=[2500, 5000],
         incl=[("Silkscreen", 50, 0)],
         photos=[("02-slim-coolie-black", "")],
         summary='Slim insulating sleeve sized for 12 oz. slim cans.',
         grids=[("", [(100, 299, 0.98), (300, 499, 0.62), (500, 999, 0.61), (1000, 2499, 0.60),
                      (2500, 4999, 0.598), (5000, 0, 0.487)])],
         setup=[("Silkscreen", 50)], run=[],
         colors=["Black"],
         imprint='2.45"W x 3.65"H'),
    # WBPromotion KZ98409-FullM (same ESP+ product as the collapsible cooler), grid "Neoprene Can Coolers - Full Color
    # Imprint with Solid Color Background Slim 12oz": black (PMS) background with the full-color logo.
    dict(name="Neoprene Slim Can Cooler", esp_name="Collapsible Can Cooler Holder - Neoprene Slim 12oz, full color on solid background",
         ref="CPN-561612805", hide=[1000],
         incl=[("Full color dye-sublimated", 50, 0)],
         proof=20,  # WBPromotion virtual proof, required (same as the collapsible cooler)
         photos=[("02-slim-coolie-black", "")],
         summary="Neoprene sleeve for 12 oz slim cans in black, with your full-color logo.",
         grids=[("", [(100, 199, 2.578), (200, 249, 2.238), (250, 499, 2.114), (500, 999, 2.098), (1000, 0, 2.078)])],
         setup=[("Full Color Dye-Sublimated", 50)], run=[],
         colors=["Black"],
         imprint="Full-color logo on a black background"),
    dict(name="2L Waterproof Dry Bag", ref="CPN-510819054",
         hide=[500, 1000, 3000],
         incl=[("Silkscreen", 50, 0)],
         photos=[("03-dry-bag-black-white", "")],
         summary='2-liter waterproof dry bag for swimming, kayaking and beach trips.',
         grids=[("", [(100, 299, 9.417), (300, 499, 9.117), (500, 999, 8.85), (1000, 2999, 8.60), (3000, 0, 8.383)])],
         setup=[("Silkscreen imprint charge", 50)], run=[],
         colors=["Black", "Black-Green", "Black-Orange", "White", "Purple", "Army Green"],
         imprint='2" x 2" · Front'),
    dict(name="Basic Manicure Set", ref="CPN-510819034",
         hide=[2500, 5000],
         incl=[("Pad print", 40, 0)],
         photos=[("04-manicure-set-all-colors", "All three colors"), ("04-manicure-set-clear", "Clear"), ("04-manicure-set-pink", "Pink"), ("04-manicure-set-blue", "Indigo")],
         summary='Compact manicure set in a carry pouch.',
         grids=[("", [(250, 499, 2.92), (500, 999, 2.54), (1000, 2499, 2.21), (2500, 4999, 1.92), (5000, 0, 1.87)])],
         setup=[("Pad Print", 40)], run=[],
         colors=["Clear", "Pink", "Indigo"],
         imprint='1 1/2"W x 1"H · Front'),
    dict(name="Deluxe First Aid Event Kit", ref="CPN-558607411",
         hide=[1000, 2500],
         incl=[("Screen print", 55, 0)],
         photos=[("05-first-aid-kit-red", "Red"), ("05-first-aid-kit-black", "Black")],
         summary='Clip-on mini first aid kit with lip balm, ibuprofen, bandages, BZK towelettes, first aid cream, sanitizer and an adhesive pad.',
         grids=[("", [(100, 249, 4.65), (250, 499, 4.55), (500, 999, 4.45), (1000, 2499, 4.35), (2500, 0, 4.25)])],
         setup=[("Screen Printed", 55)], run=[],
         colors=["Red", "Black"],
         imprint='1 1/2"H x 3"W, 1 3/4"H x 3"W · Front, Back'),
    dict(name="Sound Zone Wireless Earbuds", esp_name="Sound Zone TWS & ANC Earbuds Set", ref="CPN-510818975",
         hide=[100, 250],
         incl=[("Digibrite (full color)", 50, 0)],
         photos=[("06-earbuds-black", "")],
         summary='Wireless Bluetooth earbuds with active noise cancelling.',
         grids=[("", [(10, 19, 46.89), (20, 49, 45.52), (50, 99, 44.19), (100, 249, 42.90), (250, 0, 41.65)])],
         setup=[("Silk Screen", 40), ("Digibrite", 50)], run=[],
         colors=["Black", "White/Blue", "White/Lime", "White/Red"],
         imprint='0.75"H x 0.75"W · Front'),
    dict(name="Boxed Cleaner Kit", ref="CPN-510818957",
         hide=[1000, 2500],
         incl=[("1-Color", 45, 0)],
         photos=[("07-cleaner-kit-all-colors", "")],
         summary='Boxed cleaning kit with a 2 oz. spray cleaner, cleaning cloth and optional screwdriver keychain.',
         grids=[("1-Color", [(100, 249, 4.75), (250, 499, 4.57), (500, 999, 4.33), (1000, 2499, 3.93), (2500, 0, 3.76)])],
         setup=[("1-Color", 45), ("Full Color", 65), ('3.5" x 2" double-sided insert card', 25)], run=[],
         colors=["Navy Blue 288 U", "Cherry Red 199 U", "Black", "Stone Grey 420 U", "White"],
         imprint='2.25" x 2.25", 1.75" x 1.5" · Cloth, Bottle label'),
    dict(name="Stainless Steel Cup", ref="CPN-510818918",
         hide=[1000, 2500, 5000],
         incl=[("Silkscreen", 50, 0)],
         photos=[("08-cup-black", "Black"), ("08-cup-white", "White"), ("08-cup-lifestyle", "Both colors")],
         summary='Wide-mouth stainless steel cup; dishwasher safe and easy to clean.',
         grids=[("", [(50, 99, 3.72), (100, 249, 3.38), (250, 499, 3.13), (500, 999, 2.98), (1000, 2499, 2.90),
                      (2500, 4999, 2.81), (5000, 0, 2.73)])],
         setup=[("Silkscreen", 50)], run=[],
         colors=["Black", "White"],
         imprint='1.57" x 0.78" · Front, Back'),
    dict(name='Premium Caddy Golf Towel', esp_name="Caddy Golf Towel White with Black Stripes", ref="CPN-510818893",
         hide=[150],
         incl=[("Screen print", 50, 0)],
         photos=[("09-golf-towel", "")],
         summary='Extra-large 22" × 44" golf towel in soft, absorbent cotton.',
         grids=[("", [(50, 74, 20.99), (75, 149, 20.49), (150, 0, 19.99)])],
         setup=[("Screen Print", 50)], run=[],
         colors=["White-Black"],
         imprint='3" x 13"'),
    dict(name="Leatherman® Rev", ref="CPN-557079749",
         hide=[144],
         incl=[("Laser engraving", 70, 0)],
         proof=12.50,  # paper proof, flagged required in ESP+
         photos=[("10-leatherman-closed", "Closed"), ("10-leatherman-open", "Open")],
         summary='Stainless steel multi-tool with pliers, screwdrivers, wire cutters and more; 4" closed.',
         grids=[("", [(24, 47, 66.50), (48, 143, 65.50), (144, 0, 62.95)])],
         setup=[("Laser Engraving", 70)], run=[],
         colors=["Silver"],
         imprint='3/8"H x 1 1/2"L, 5/16" x 1" · Back of handle, Main blade'),
    dict(name='3-LED Mini Flashlight', esp_name="3 LED Portable Mini Flashlight Key Chain", ref="CPN-561715023",
         hide=[3000, 8000, 12000],
         incl=[("", 0, 0)],
         photos=[("11-flashlight-silver", "Silver"), ("11-flashlight-red", "Red"), ("11-flashlight-blue", "Blue"), ("11-flashlight-black", "Black")],
         summary='Compact 3-LED flashlight on a key chain clip; durable and easy to carry.',
         grids=[("", [(100, 199, 2.58), (200, 399, 1.84), (400, 999, 1.58), (1000, 2999, 1.28), (3000, 7999, 1.21),
                      (8000, 11999, 1.10), (12000, 0, 0.88)])],
         setup=[], run=[], note="Pricing based on a 1-color, 1-side logo.",
         colors=["Silver", "Red", "Blue", "Black"],
         imprint='0.9" x 0.6"'),
    dict(name="Mobile Office Pencil Case", ref="CPN-510818744",
         incl=[("Multi-color print", 110, 1.25)],  # full-color logo: Gemline multi-color setup $110 + $1.25/pc run
         photos=[("12-pencil-case", ""), ("12-pencil-case-filled", "")],
         summary='Zippered pencil case with a fully lined interior, front slash pocket and side snap for clipping; '
                 'your logo in full color.',
         grids=[("", [(65, 0, 7.12)])],
         setup=[("Multi-Color", 110)], run=[("Multi-color run charge", 1.25)],
         colors=["Black"],
         imprint='3.25"W x 1.5"H, 3"W x 1.5"H · Front pocket center'),
    dict(name='3" × 5" Waterproof Notebook', esp_name='3"x 5" Waterproof Notebook Police Notepad', ref="CPN-510818710",
         hide=[1000],
         incl=[("", 0, 0)],
         photos=[("13-notepad-black-gray", "")],
         summary='Pocket-size 3" × 5" waterproof notebook.',
         grids=[("", [(300, 499, 2.11), (500, 999, 1.64), (1000, 0, 1.34)])],
         setup=[], run=[], note="Pricing based on one-color, one-location logo imprinting.",
         colors=["Black", "Gray"],
         imprint=""),
    dict(name='Magnetic Wireless Power Bank', esp_name="Magnetic Two-way Fast Charging Power Bank", ref="CPN-510818679",
         hide=[250, 500, 1000, 3000],
         incl=[("", 0, 0)],
         photos=[("14-power-bank", "")],
         summary='15W fast-charging magnetic wireless power bank.',
         grids=[("", [(100, 249, 33.95), (250, 499, 33.15), (500, 999, 32.333), (1000, 2999, 31.533), (3000, 0, 28.383)])],
         setup=[], run=[],
         colors=["Black"],
         imprint=""),
    dict(name="15 Oz. BruMate Muv Fashion Colors", ref="CPN-510818653",
         hide=[96, 288, 480],
         incl=[("Laser engrave", 45, 2.0)],
         photos=[("15-brumate-mug", "")],
         summary='15 oz. insulated stainless steel travel mug with a spill-resistant lid.',
         grids=[("", [(24, 47, 52.91), (48, 95, 46.01), (96, 287, 40.01), (288, 479, 34.79), (480, 0, 30.25)])],
         setup=[("Laser Engrave / UV Print", 45), ("CB Drinkware Small", 95)],
         run=[("Laser Engrave / UV Print", 2.00)],
         colors=["Dune", "Guava", "Lilac Dusk", "Nightfall Blue", "Sage", "Lavender"],
         imprint='2.5"H x 2.5"W, 1.0"H x 2.5"W · Side 1 top, Side 1 bottom, Side 2 top'),
    dict(name="The Madelyn Cotton Canvas Tote Bag", ref="CPN-510818543",
         hide=[100, 250], client=False,  # replaced by the 24 oz Large Canvas Boat Tote (Oct 14)
         incl=[("Transfer (full color)", 95, 0)],
         photos=[("16-tote-black", "Natural/Black"), ("16-tote-navy", "Natural/Navy"), ("16-tote-red", "Natural/Red")],
         summary='Cotton canvas boat tote with an open main compartment and 20" handles.',
         grids=[("", [(10, 19, 34.97), (20, 49, 30.41), (50, 99, 26.44), (100, 249, 22.99), (250, 0, 19.99)])],
         setup=[("Silk Screen", 45), ("Transfer", 95), ("Embroidery tape charge, new order", 100)],
         run=[("Embroidery metallic thread", 0.35)],
         colors=["Natural/Black", "Natural/Navy", "Natural/Red"],
         imprint='10.0"H x 4.0"W · Side 1'),
    # Added to the ESP+ presentation on Oct 13. The pen uses its imprinted price grid (ESP+ also holds an
    # unimprinted grid $0.20 lower); Laser Max (+$0.20 ea) and Color Jet (+$0.30 ea) are not included.
    dict(name='Tres-Chic Metal Stylus Pen', esp_name="Tres-Chic w/ Stylus - Laser Engraved - Metal Pen", ref="CPN-558978248",
         hide=[2500, 5000],
         incl=[("Laser engraving", 0, 0)],
         photos=[("17-pen-all-colors", "All five colors"), ("17-pen-navy", "Navy Blue"), ("17-pen-bright-red", "Bright Red"),
                 ("17-pen-dark-red", "Dark Red"), ("17-pen-gunmetal", "Gunmetal"), ("17-pen-black", "Black")],
         summary='Metal pen with a stylus tip and laser-engraved imprint.',
         grids=[("", [(100, 499, 0.98), (500, 999, 0.96), (1000, 2499, 0.94), (2500, 4999, 0.92), (5000, 0, 0.90)])],
         setup=[], run=[("Laser Max", 0.20), ("Color Jet", 0.30)], note="Pricing is for a laser-engraved imprint.",
         colors=["Navy Blue-Silver", "Bright Red-Silver", "Dark Red-Silver", "Gunmetal-Silver", "Black-Silver"],
         imprint='2"W x 0.295"H'),
    dict(name="Platinum Golf Kit", ref="CPN-559350442",
         hide=[150],
         incl=[("Full color", 80, 0)],
         photos=[("18-golf-kit", "")],
         summary='Golf kit with Pro V1 balls, divot tool, ball markers, brush and pouch, all with a full-color imprint.',
         grids=[("", [(25, 74, 56.99), (75, 149, 55.99), (150, 0, 54.99)])],
         setup=[("Full color", 80)], run=[],
         colors=["Assorted"],
         imprint='7/8" diameter on golf balls, ball markers and pouch; 5/8" x 1/2" on D-brush'),    # Added to the ESP+ presentation on Oct 13. ESP+ price includes a single-color, single-location imprint;
    # totals here assume the full-color logo shown in the photos (4CP heat transfer: $156 setup + $2.50 each).
    dict(name="The Rebel Umbrella", ref="CPN-510834342",
         hide=[600, 1200],
         incl=[("4CP heat transfer (full color)", 156, 2.50)],
         photos=[("19-umbrella-black-black", "Black-Black"), ("19-umbrella-black-gray", "Black-Gray"),
                 ("19-umbrella-black-white", "Black-White"), ("19-umbrella-black-red", "Black-Red"),
                 ("19-umbrella-black-lime", "Black-Lime"), ("19-umbrella-navy-white", "Navy Blue-White"),
                 ("19-umbrella-royal-white", "Royal Blue-White"), ("19-umbrella-red-white", "Red-White")],
         summary='Inverted 48" arc umbrella with manual open and close, a rubberized grip handle and a contrasting underside color.',
         grids=[("", [(25, 99, 23.20), (100, 249, 22.30), (250, 599, 21.90), (600, 1199, 21.40), (1200, 0, 20.50)])],
         setup=[("Screen Print, per color", 56), ("Heat Transfer, 1 color", 56), ("Heat Transfer, 2 or 3 color", 125),
                ("Heat Transfer, 4 color/4CP", 156)],
         run=[("Heat Transfer 2 color", 1.25), ("Heat Transfer 3 color", 2.00), ("Heat Transfer 4 color/4CP", 2.50)],
         colors=["Black-Black", "Black-Gray", "Black-White", "Black-Red", "Black-Lime", "Navy Blue-White",
                 "Royal Blue-White", "Red-White"],
         imprint='7" Wide x 5" High'),    dict(name="16 ft Locking Tape Measure", esp_name="16 Ft Tape Measure", ref="CPN-11626739",
         hide=[2500],
         incl=[("Full color digital print", 50, 0)],
         photos=[("20-tape-measure-all-colors", "All four colors"), ("20-tape-measure-white", "White"),
                 ("20-tape-measure-red", "Red"), ("20-tape-measure-blue", "Blue"), ("20-tape-measure-yellow", "Yellow")],
         summary="16-foot retractable metal tape with metric and English markings, a push-button lock and a metal belt clip.",
         grids=[("", [(250, 499, 6.25), (500, 749, 5.95), (750, 999, 5.65), (1000, 2499, 5.35), (2500, 0, 5.05)])],
         setup=[("Full Color Digital Print", 50)], run=[],
         colors=["White", "Red", "Blue", "Yellow"],
         imprint='1 1/4" dia.'),
    dict(name="Women's Ponytail Cap", esp_name="Women's Hat Ponytail Baseball Cap", ref="CPN-560970190",
         hide=[1000, 5000, 10000, 20000],
         incl=[("Heat transfer", 50, 0)],
         hero=True,  # first photo large so the ponytail opening in its inset is readable
         photos=[("21-ponytail-cap-light-blue", "Light Blue"),
                 ("21-ponytail-cap-white", "White"),
                 ("21-ponytail-cap-light-gray", "Light Gray"),
                 ("21-ponytail-cap-ivory", "Ivory"),
                 ("21-ponytail-cap-dark-gray", "Dark Gray"),
                 ("21-ponytail-cap-black", "Black"),
                 ("21-ponytail-cap-navy-blue", "Navy Blue")],
         summary="Quick-dry mesh cap with a ponytail opening, for golf, running and outdoor sports.",
         grids=[("", [(100, 499, 9.75), (500, 999, 9.14), (1000, 4999, 8.42), (5000, 9999, 7.99),
                      (10000, 19999, 6.99), (20000, 0, 5.60)])],
         setup=[("Heat Transfer", 50)], run=[],
         colors=["White", "Light Gray", "Ivory", "Dark Gray", "Black", "Navy Blue", "Light Blue"],
         imprint='2.5"L x 2"W · Front'),    # ESP+ prices this cap blank; decoration is extra and its run charge drops with quantity, starting at 48 pieces.
    # Totals here assume embroidery (up to 7,000 stitches): $84 setup plus the per-piece run charge for the tier.
    dict(name="Men's Relaxed Golf Cap", esp_name="6 Panels Relaxed Golf Hat Dad Cap", ref="CPN-559277213",
         hide=[12, 576, 1008],
         incl=[("Embroidery", 84, {48: 6.67, 144: 5.84, 576: 5.00, 1008: 4.59})],
         photos=[("22-cap-black", "Black"),
                 ("22-cap-raspberry-red", "Raspberry Red"),
                 ("22-cap-royal", "Royal"),
                 ("22-cap-sky-blue", "Sky Blue"),
                 ("22-cap-forest-green", "Forest Green"),
                 ("22-cap-red", "Red"),
                 ("22-cap-brown", "Brown"),
                 ("22-cap-burgundy", "Burgundy"),
                 ("22-cap-charcoal", "Charcoal"),
                 ("22-cap-light-blue", "Light Blue"),
                 ("22-cap-white", "White"),
                 ("22-cap-stone", "Stone")],
         summary="Pre-washed chino twill six-panel cap with a low-profile unstructured fit, pre-curved bill and slide buckle.",
         grids=[("", [(12, 47, 6.667), (48, 143, 6.583), (144, 575, 6.50), (576, 1007, 6.417), (1008, 0, 6.333)])],
         setup=[("Embroidered Setup", 84), ("Heat Transfer Setup", 84)],
         run=[("Embroidered, 48+", 6.67), ("Embroidered, 144+", 5.84), ("Heat Transfer, 48+", 5.00), ("Heat Transfer, 144+", 4.17)],
         colors=["Black", "Raspberry Red", "Royal", "Sky Blue", "Forest Green", "Red", "Brown", "Burgundy", "Charcoal", "Light Blue", "White", "Stone"],
         imprint="3x5"),
    # Alternatives added to the ESP+ presentation Oct 14. Photos (logo mockups) still to come.
    dict(name="Large Canvas Boat Tote", esp_name="24 oz Large Heavyweight Cotton Canvas Tote", ref="CPN-562946127",
         hide=[250], incl=[("Full color", 50, 0)],
         photos=[("23-boat-tote-red", "Natural/Red"), ("23-boat-tote-black", "Natural/Black"), ("23-boat-tote-gray", "Natural/Gray")],
         summary='Large 24 oz heavyweight cotton canvas boat tote, 24" W x 14" H x 7" D, with solid-color handles and trim.',
         grids=[("", [(25, 49, 18.58), (50, 99, 16.50), (100, 249, 15.50), (250, 0, 14.50)])],
         setup=[("Full Color", 50)], run=[],
         colors=["Natural/Red", "Natural/Black", "Natural/Gray"],
         imprint='6" H x 6" W · Front or back'),
    dict(name="The Rebel Inverted Umbrella", esp_name="The Rebel", ref="CPN-560204161",
         hide=[250, 600], incl=[("Heat transfer", 60, 0)], photos=[], client=False,  # 1-color only (ESP+ Full Color Process: No)
         summary='Inverted-closing 48" arc umbrella in pongee fabric with a straight rubberized grip handle.',
         grids=[("", [(25, 99, 20.75), (100, 249, 19.90), (250, 599, 19.55), (600, 0, 19.05)])],
         setup=[("Heat Transfer", 60)], run=[],
         colors=["Navy Blue/White", "Red/White", "Royal Blue/White", "Black/Gray", "Black", "Royal Blue", "Red"],
         imprint='7" W x 5" H · Umbrella panel'),
    dict(name="Two-Tone Inversion Umbrella", esp_name="48 inch Arc Two-Tone Inversion Umbrella", ref="CPN-561592132",
         hide=[200, 500], incl=[("Full color heat transfer", 80, 0)],
         photos=[("24-twotone-red", "Black/Red"), ("24-twotone-royal", "Black/Royal Blue"), ("24-twotone-gray", "Black/Gray"),
                 ("24-twotone-orange", "Black/Orange"), ("24-twotone-yellow", "Black/Yellow"), ("24-twotone-purple", "Black/Purple")],
         summary='48" arc reverse-folding umbrella with a double-layer two-tone canopy and C-shaped handle.',
         grids=[("", [(50, 99, 13.15), (100, 199, 12.587), (200, 499, 12.45), (500, 0, 6.05)])],
         setup=[("Heat Transfer, Full Color", 80)], run=[],
         colors=["Black/Red", "Black/Royal Blue", "Black/Gray", "Black/Orange", "Black/Yellow", "Black/Purple"],
         imprint='7.88" L x 5.91" H · Top'),
    dict(name="Full-Color Slim Can Cooler", esp_name="One or Full Color Can Cooler Beverage Holder- Slim", ref="CPN-560941818",
         hide=[1000], incl=[("Full color", 0, 0)], photos=[("02-slim-coolie-black", "")], client=False,  # dropped Oct 14: client wants black (First Stage slim)
         summary="Slim foam can cooler for 12 oz slim cans, printed full color with a full-color background.",
         grids=[("", [(100, 199, 1.60), (200, 299, 1.48), (300, 499, 1.44), (500, 999, 1.34), (1000, 0, 1.22)])],
         setup=[], run=[],
         colors=["Any color (full-color print)"],
         imprint="Full wrap"),
]

MAX_COLORS = 12
PER_PAGE = 2
# The recommended package for the budget (display name -> quantity). Built around the items the client
# asked for: everyday giveaways at volume tiers, premium gifts at their minimums.
PACKAGE = {
    "Leatherman® Rev": 24,
    "Stainless Steel Cup": 125,
    "Two-Tone Inversion Umbrella": 50,
    "Collapsible Can Cooler": 630,
    "Neoprene Slim Can Cooler": 500,
    "Mobile Office Pencil Case": 75,
    "Tres-Chic Metal Stylus Pen": 500,
    "3-LED Mini Flashlight": 100,
    "Large Canvas Boat Tote": 25,
}
# Estimated shipping for PACKAGE at the freight study's EXPECTED level (conservative: leaves room for freight error;
# the cheapest-option estimate is $425.66), ship-to 31904, and Georgia sales tax for ZIP 31904 (Muscogee County 9%,
# freight taxable). Must equal the deal tracker's Dashboard B18 (build_tracker.py verify checks it). Oct 14.
EST_FREIGHT = 657.66
TAX_RATE = 0.09
# Advised against for this budget (display name -> reason, after the per-piece cost at the minimum).
SKIP = {
    "Magnetic Wireless Power Bank": "over 40% of the budget on one item",
    "Platinum Golf Kit": "better as a separate executive gift",
    "15 Oz. BruMate Muv Fashion Colors": "premium price for a giveaway",
    "Sound Zone Wireless Earbuds": "high cost per recipient",
}


def e(s):
    return html.escape(str(s), quote=False)


def unit(v):
    # Catalog prices are kept to the tenth of a cent, exactly as ESP+ lists them (e.g. $0.964), so the
    # client's invoice matches the catalog; +1e-9 guards float noise. Line totals are rounded to the cent.
    return round(v + 1e-9, 3)


def each(v):
    """A per-piece price as ESP+ shows it: two decimals, or three when the catalog price has a tenth of a cent."""
    s = f"{unit(v):,.3f}"
    return f"${s[:-1]}" if s.endswith("0") else f"${s}"


def money(v):
    return f"${unit(v):,.2f}"


def fee(v):
    """Setup fees read as whole dollars when they are whole ($70, not $70.00)."""
    return f"${v:,.0f}" if float(v).is_integer() else money(v)


def run_at(run, lo):
    """The per-piece run charge for the price tier that starts at quantity lo."""
    return run.get(lo, 0) if isinstance(run, dict) else run


def total(q, price, setup, run):
    """Order total at quantity q: the printed unit price plus any run charge, times q, plus setup."""
    return round(q * (unit(price) + run_at(run, q)) + 1e-9, 2) + setup


def photo_uri(stem):
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = PHOTOS / f"{stem}.{ext}"
        if p.exists():
            mime = mimetypes.guess_type(p.name)[0] or "image/jpeg"
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
    raise FileNotFoundError(f"photo missing: {stem}")


def logo_uri():
    """The client logo, if a logo.png / .jpg / .svg / .webp file sits next to this script."""
    for ext in ("png", "jpg", "jpeg", "svg", "webp"):
        p = HERE / f"logo.{ext}"
        if p.exists():
            mime = "image/svg+xml" if ext == "svg" else (mimetypes.guess_type(p.name)[0] or "image/png")
            return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
    return None


def photo_aspect(stem):
    """Width / height of a photo, read with sips."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = PHOTOS / f"{stem}.{ext}"
        if p.exists():
            out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(p)],
                                 capture_output=True, text=True, check=True).stdout
            w, h = (int(x) for x in re.findall(r"pixel(?:Width|Height): (\d+)", out))
            return w / h
    raise FileNotFoundError(f"photo missing: {stem}")


def gallery(p):
    """The photo panel: identical outer size for every product, photos tiled inside it."""
    n = len(p["photos"])
    if n == 0:
        return '<div class="gal"></div>'  # panel stays empty until the product's photos arrive
    figs = ""
    for stem, cap in p["photos"]:
        caption = f"<figcaption>{e(cap)}</figcaption>" if cap else ""
        figs += f'<figure><div class="ph"><img src="{photo_uri(stem)}" alt=""></div>{caption}</figure>'
    if p.get("hero") and n > 2:
        layout = "gh"
    elif n == 1:
        layout = "g1"
    elif n == 2:
        # a wide first photo (the closed multi-tool) sits full width above the second
        layout = "gs" if photo_aspect(p["photos"][0][0]) >= 1.8 else "g2"
    else:
        layout = "g4" if n <= 4 else "g6" if n == 6 else "g9" if n <= 9 else "g12"
    return f'<div class="gal {layout}">{figs}</div>'


def qty_range(lo, hi):
    return f"{lo:,} up to {hi:,}" if hi else f"{lo:,} and up"


def client_products():
    """Products shown in the client PDF (some are kept only for internal comparison)."""
    return [p for p in PRODUCTS if p.get("client", True)]


def by_name(name):
    return next(p for p in PRODUCTS if p["name"] == name)


def tier_for(p, q):
    """The price tier (lo, hi, price) that quantity q falls in."""
    return next(t for t in p["grids"][0][1] if t[0] <= q and (not t[1] or q <= t[1]))


def each_at(p, q):
    """All-in price per piece at quantity q: the unit price plus any run charge."""
    lo, _, price = tier_for(p, q)
    return unit(price) + run_at(p["incl"][0][2], lo)


def one_time(p):
    """One-time fees in every total: the decoration setup plus any required proof charge."""
    return p["incl"][0][1] + p.get("proof", 0)


def order_total(p, q):
    return round(q * each_at(p, q) + 1e-9, 2) + one_time(p)


def recommended(p):
    """(quantity, order total) when the product is in the recommended package, else None."""
    q = PACKAGE.get(p["name"])
    return (q, order_total(p, q)) if q else None


def shown_tiers(p):
    return [t for t in p["grids"][0][1] if t[0] not in p.get("hide", ())]


def price_table(p):
    """One row per price-break range: unit price, and the all-in total at the low end of the range."""
    rec = recommended(p)
    rec_lo = tier_for(p, rec[0])[0] if rec else None
    grids, incl = p["grids"], p["incl"]
    head = '<tr><th class="q">Quantity</th>' + "<th>Each</th><th>Order total</th>" * len(grids) + "</tr>"
    rows = ""
    for i, (lo, hi, _) in enumerate(grids[0][1]):
        if lo in p.get("hide", ()):
            continue
        cells = ""
        for (_, prices), (_, setup, run) in zip(grids, incl):
            price = prices[i][2]
            fees = setup + p.get("proof", 0)
            cells += f'<td>{each(unit(price) + run_at(run, lo))}</td><td class="t">{money(total(lo, price, fees, run))}</td>'
        rows += f'<tr{" class=\"rec\"" if lo == rec_lo else ""}><td class="q">{qty_range(lo, hi)}</td>{cells}</tr>'
    return f'<table class="pt"><thead>{head}</thead><tbody>{rows}</tbody></table>'


def totals_note(p):
    setup, proof = p["incl"][0][1], p.get("proof", 0)
    parts = [f"{fee(v)} {what} fee" for v, what in ((setup, "setup"), (proof, "proof")) if v]
    tail = f" and include a one-time {' and '.join(parts)}" if parts else ""
    return f'<p class="note">Order totals use the lowest quantity in each range{tail}.</p>'


def rec_line(p):
    rec = recommended(p)
    if not rec:
        return ""
    return (f'<p class="recq"><span>Recommended qty.</span>{rec[0]:,}'
            f'<em>{money(rec[1])} order total</em></p>')


def card(n, p):
    colors = p["colors"]
    shown = ", ".join(colors[:MAX_COLORS])
    if len(colors) > MAX_COLORS:
        shown += f", +{len(colors) - MAX_COLORS} more"
    return f"""
<section class="card">
  {gallery(p)}
  <div class="info">
    <div class="num">{n:02d}</div>
    <h2>{e(p["name"])}</h2>
    <p class="sum">{e(p["summary"])}</p>
    {price_table(p)}
    {rec_line(p)}
    {totals_note(p)}
    <p class="colors"><span>Colors</span>{e(shown)}</p>
  </div>
</section>"""


def package_rows():
    out, pieces, spend = "", 0, 0
    for name, q in PACKAGE.items():
        p = by_name(name)
        t = order_total(p, q)
        pieces, spend = pieces + q, spend + t
        out += (f'<tr><td class="nm">{e(name)}</td><td class="q">{q:,}</td>'
                f'<td class="q">{each(each_at(p, q))}</td><td class="pr">{money(t)}</td></tr>')
    out += (f'<tr class="sum"><td class="nm">Merchandise ({len(PACKAGE)} items)</td><td class="q">{pieces:,}</td>'
            f'<td></td><td class="pr">{money(spend)}</td></tr>')
    tax = round(TAX_RATE * (spend + EST_FREIGHT) + 1e-9, 2)
    grand = round(spend + EST_FREIGHT + tax, 2)
    out += (f'<tr class="add"><td class="nm">Estimated shipping</td><td></td><td></td><td class="pr">{money(EST_FREIGHT)}</td></tr>'
            f'<tr class="add"><td class="nm">Georgia sales tax ({TAX_RATE:.0%})</td><td></td><td></td><td class="pr">{money(tax)}</td></tr>'
            f'<tr class="grand"><td class="nm">Estimated total</td><td></td><td></td><td class="pr">{money(grand)}</td></tr>')
    return out, spend


def skip_items():
    out = ""
    for name, why in SKIP.items():
        p = by_name(name)
        lo = shown_tiers(p)[0][0]
        per = order_total(p, lo) / lo
        out += f'<li><b>{e(name)}</b>{money(per)} each incl. setup at the {lo:,} minimum; {e(why)}.</li>'
    return out


def price_list():
    ncol = max(len(shown_tiers(p)) for p in client_products())
    rows = ""
    for i, p in enumerate(client_products(), 1):
        tiers = shown_tiers(p)
        cells = ""
        for lo, hi, _ in tiers:
            cells += f'<td class="tier"><span>{lo:,}+</span>{each(each_at(p, lo))}</td>'
        cells += "<td></td>" * (ncol - len(tiers))
        fees = one_time(p)
        rec = recommended(p)
        rows += (f'<tr{" class=\"in\"" if rec else ""}><td class="n">{i:02d}</td><td class="nm">{e(p["name"])}</td>'
                 f'{cells}<td class="q">{fee(fees) if fees else "None"}</td>'
                 f'<td class="q rq">{f"{rec[0]:,}" if rec else ""}</td></tr>')
    head = (f'<tr><th>No.</th><th>Product</th><th colspan="{ncol}" class="c">Price each, by quantity</th>'
            f'<th class="r">One-time</th><th class="r">Recommended</th></tr>')
    # Page 1 fits 9 package rows at normal spacing; 10 or 11 rows tighten the price list's line spacing.
    dense = " dense" if len(PACKAGE) > 9 or len(client_products()) > 22 else ""
    return f'<table class="plist{dense}"><thead>{head}</thead><tbody>{rows}</tbody></table>'


def page(body, num, total_pages, first=False):
    logo = logo_uri()
    mark = f'<img src="{logo}" alt="">' if logo else e(CLIENT)
    head = "" if first else (f'<header class="run"><span class="who">{mark}<span>Product &amp; Pricing Overview</span></span>'
                             f'<span>{e(DATE)}</span></header>')
    return f"""
<div class="page{' first' if first else ''}">
  {head}
  <main>{body}</main>
  <footer><span></span><span>Page {num} of {total_pages}</span></footer>
</div>"""


CSS = """
@page { size: 8.5in 11in; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --ink:#1b232e; --mute:#5f6b7a; --rule:#dde2e8; --tint:#f4f6f8; --accent:#1f3a5f; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: "Avenir Next", "Helvetica Neue", Helvetica, Arial, sans-serif; color: var(--ink);
       font-size: 9.4pt; line-height: 1.45; }
.page { width: 8.5in; height: 11in; padding: 0.5in 0.6in 0.42in; display: flex; flex-direction: column;
        page-break-after: always; overflow: hidden; }
.page:last-child { page-break-after: auto; }
main { flex: 1; display: flex; flex-direction: column; min-height: 0; }
header.run { display: flex; justify-content: space-between; align-items: center; font-size: 8pt;
             color: var(--mute); padding-bottom: 9pt; border-bottom: 1.5pt solid var(--accent); }
header.run .who { display: flex; align-items: center; gap: 12pt; }
header.run .who img { height: 15pt; width: auto; }
footer { display: flex; justify-content: space-between; font-size: 7.6pt; color: var(--mute);
         border-top: .75pt solid var(--rule); padding-top: 7pt; }

/* small labels: the one place letter-spaced capitals are used */
.label, .meta dt, h3, table.pkg th, table.plist th { font-size: 7pt; font-weight: 600; letter-spacing: .07em;
                                      text-transform: uppercase; color: var(--mute); }

/* cover */
.title { border-top: 4pt solid var(--accent); padding-top: 9pt; }
.title .lead { display: flex; justify-content: space-between; align-items: center; gap: 24pt; }
.title .logo { height: 0.5in; width: auto; }
.title .doc { text-align: right; }
.title h1 { font-size: 22pt; line-height: 1.12; font-weight: 700; letter-spacing: -.012em; }
.title .sub { font-size: 10.5pt; color: var(--mute); margin-top: 3pt; }
.meta { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0 18pt; margin-top: 10pt;
        padding: 6pt 0; border-top: .75pt solid var(--rule); border-bottom: .75pt solid var(--rule); }
.meta dd { font-size: 9.4pt; margin-top: 1pt; }
h3 { color: var(--accent); margin-bottom: 5pt; }
.exec { margin-top: 10pt; }
.exec .leadp { font-size: 9pt; line-height: 1.42; margin-bottom: 6pt; }
.exec-grid { display: grid; grid-template-columns: 1.45fr 1fr; gap: 18pt; align-items: start; }
table.pkg, table.plist { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
table.pkg { font-size: 8.8pt; }
table.pkg th, table.plist th { text-align: left; padding: 2pt 5pt; border-bottom: 1pt solid var(--ink); }
table.pkg th.r, table.plist th.r { text-align: right; }
table.plist th.c { text-align: center; }
table.pkg td { padding: 1.2pt 5pt; border-bottom: .75pt solid var(--rule); }
table.pkg tr.add td { border-bottom: 0; color: var(--mute); padding-top: 1pt; padding-bottom: 1pt; }
table.pkg tr.grand td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; color: var(--accent); }
table.pkg tr.sum td { border-top: 1pt solid var(--ink); border-bottom: 0; font-weight: 700; }
table.pkg .q, table.pkg .pr, table.plist .q { text-align: right; white-space: nowrap; }
table.pkg .pr { font-weight: 600; }
.skip h4 { color: var(--accent); margin-bottom: 4pt; font-size: 7pt; font-weight: 600; letter-spacing: .07em;
           text-transform: uppercase; }
.skip ul { list-style: none; }
.skip li { font-size: 8pt; line-height: 1.32; color: var(--mute); margin-bottom: 4pt; }
.skip li b { display: block; color: var(--ink); font-weight: 600; }
h3.pl { margin-top: 6pt; }
table.plist { font-size: 8pt; }
table.plist td { padding: 0.8pt 5pt; border-bottom: .75pt solid var(--rule); white-space: nowrap; }
table.plist.dense { font-size: 7.4pt; }
table.plist.dense td { line-height: 1.18; padding-top: 0.6pt; padding-bottom: 0.6pt; }
table.plist.dense td.tier span { font-size: 6.6pt; }
table.plist .n { color: var(--accent); font-weight: 600; width: 20pt; }
table.plist .nm { font-weight: 500; white-space: normal; }
table.plist td.tier { text-align: right; }
table.plist td.tier span { color: var(--mute); font-size: 7.2pt; margin-right: 4pt; }
table.plist tr.in td { background: #e3ebf5; }
table.plist tr.in .nm { font-weight: 600; }
table.plist .rq { font-weight: 700; color: var(--accent); }

/* product sections: two per page, same height, same photo panel, same text column */
.card { flex: 1 1 0; display: flex; gap: 0.3in; align-items: flex-start; padding: 16pt 0 0;
        border-bottom: .75pt solid var(--rule); min-height: 0; }
.card:last-of-type { border-bottom: 0; }
.gal { flex: 0 0 3.6in; height: 3.6in; border: .75pt solid var(--rule); border-radius: 6pt;
       background: var(--tint); padding: 6pt; display: grid; gap: 4pt; align-content: center;
       justify-content: center; align-items: end; }
.gal figure { width: var(--w); }
.gal .ph { width: var(--w); display: flex; align-items: center; justify-content: center; }
.gal img { max-width: 100%; max-height: var(--h); object-fit: contain; display: block; mix-blend-mode: multiply; }
.gal figcaption { font-size: 7.6pt; line-height: 11pt; text-align: center; color: var(--mute); margin-top: 1pt; }
.gal.g1 { --w: 3.42in; --h: 3.42in; }
.gal.g2 { --w: 1.68in; --h: 3.2in; grid-template-columns: repeat(2, var(--w)); }
.gal.g4 { --w: 1.68in; --h: 1.5in; grid-template-columns: repeat(2, var(--w)); }
.gal.g4 .ph, .gal.g6 .ph { height: var(--h); }
.gal.g4 figure:last-child:nth-child(odd) { grid-column: 1 / -1; justify-self: center; }
.gal.g6 { --w: 1.1in; --h: 1.5in; grid-template-columns: repeat(3, var(--w)); }
.gal.g9 { --w: 1.1in; --h: 0.93in; display: flex; flex-wrap: wrap; }
.gal.g9 .ph { height: var(--h); }
.gal.g12 { --w: 0.8in; --h: 0.72in; display: flex; flex-wrap: wrap; }
.gal.g12 .ph { height: var(--h); }
.gal.g12 figcaption { font-size: 7pt; }
.gal.gh { --w: 0.52in; --h: 0.48in; gap: 4pt 3pt; display: flex; flex-wrap: wrap; }
.gal.gh .ph { height: var(--h); }
.gal.gh figcaption { font-size: 6.4pt; }
.gal.gh figure:first-child { --w: 3.42in; --h: 2.15in; margin-bottom: 3pt; }
.gal.gh figure:first-child figcaption { font-size: 7.6pt; }
.gal.gs { --w: 3.42in; --h: 1.3in; grid-template-columns: var(--w); justify-items: center; }
.gal.gs figure + figure { --h: 1.75in; }
.info { flex: 1; min-width: 0; padding-top: 2pt; }
.num { font-size: 8.4pt; font-weight: 700; color: var(--accent); margin-bottom: 2pt; }
h2 { font-size: 15pt; line-height: 1.22; font-weight: 600; letter-spacing: -.005em; }
.sum { color: var(--mute); margin: 5pt 0 12pt; }
table.pt { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
table.pt th, table.pt td { text-align: right; padding: 4.4pt 8pt; white-space: nowrap; }
table.pt thead th { background: var(--accent); color: #fff; font-size: 7.6pt; font-weight: 600;
                    letter-spacing: .03em; text-transform: uppercase; padding: 5.5pt 8pt; }
table.pt tbody td { font-size: 10pt; border-bottom: .75pt solid var(--rule); }
table.pt tbody tr:nth-child(odd) td { background: var(--tint); }
table.pt .q { text-align: left; }
table.pt td.t { font-weight: 700; }
table.pt tbody tr.rec td { background: #e3ebf5; }
table.pt tbody tr.rec td.q { box-shadow: inset 3pt 0 0 var(--accent); font-weight: 600; }
.recq { font-size: 9pt; font-weight: 600; color: var(--accent); margin-top: 7pt; }
.recq span { font-weight: 500; margin-right: 8pt; }
.recq em { font-style: normal; font-weight: 500; color: var(--mute); margin-left: 8pt; }
.note { font-size: 8.4pt; color: var(--mute); margin: 4pt 0 10pt; }
.colors { font-size: 9pt; }
.colors span { color: var(--mute); margin-right: 8pt; }

/* closing block on the last page */
.next { border-top: 1.5pt solid var(--accent); padding: 11pt 0 12pt; }
.next p { font-size: 9.6pt; line-height: 1.5; max-width: 6.2in; }
.next .contact { margin-top: 5pt; color: var(--mute); }
"""


def check_recommendations(doc):
    """Stops the build if the package table, the price list and the product pages disagree on any quantity."""
    text = html.unescape(doc)
    pkg_table = text[text.index('<table class="pkg">'):text.index('</table>', text.index('<table class="pkg">'))]
    pkg = dict(re.findall(r'<tr><td class="nm">([^<]+)</td><td class="q">([\d,]+)</td>', pkg_table))
    plist_table = text[text.index('<table class="plist'):text.index('</table>', text.index('<table class="plist'))]
    plist = {}
    for row in plist_table.split("<tr")[2:]:
        name = re.search(r'<td class="nm">([^<]+)</td>', row).group(1)
        rec = re.search(r'<td class="q rq">([\d,]*)</td>', row).group(1)
        if rec:
            plist[name] = rec
    pages = {}
    for chunk in text.split('<section class="card">')[1:]:
        info = chunk[chunk.index('<div class="info">'):]
        name = re.search(r"<h2>([^<]*)</h2>", info).group(1)
        m = re.search(r'<p class="recq"><span>Recommended qty.</span>([\d,]+)', info)
        if m:
            pages[name] = m.group(1)
    want = {n: f"{q:,}" for n, q in PACKAGE.items()}
    for label, got in (("package table", pkg), ("price list", plist), ("product pages", pages)):
        if got != want:
            raise SystemExit(f"recommended quantities out of sync in the {label}: {got} != {want}")
    # Order totals: each package row must match its product page, and the sum and the leftover must add up.
    cash = lambda s: round(float(s.replace("$", "").replace(",", "")), 2)
    pkg_tot = {n: cash(t) for n, t in re.findall(
        r'<tr><td class="nm">([^<]+)</td><td class="q">[\d,]+</td><td class="q">[^<]*</td><td class="pr">([^<]+)</td>', pkg_table)}
    page_tot = {}
    for chunk in text.split('<section class="card">')[1:]:
        name = re.search(r"<h2>([^<]*)</h2>", chunk).group(1)
        m = re.search(r'<p class="recq">.*?<em>([^ <]+) order total</em>', chunk)
        if m:
            page_tot[name] = cash(m.group(1))
    if pkg_tot != page_tot:
        raise SystemExit(f"order totals differ between the package table and the product pages: {pkg_tot} != {page_tot}")
    spend = cash(re.search(r'<tr class="sum">.*?<td class="pr">([^<]+)</td>', pkg_table).group(1))
    ship = cash(re.search(r'Estimated shipping</td><td></td><td></td><td class="pr">([^<]+)</td>', pkg_table).group(1))
    tax = cash(re.search(r'sales tax \(\d+%\)</td><td></td><td></td><td class="pr">([^<]+)</td>', pkg_table).group(1))
    grand = cash(re.search(r'Estimated total</td><td></td><td></td><td class="pr">([^<]+)</td>', pkg_table).group(1))
    said = cash(re.search(r"the estimated total is (\$[\d,]+\.\d\d)", text).group(1))
    if spend != round(sum(pkg_tot.values()), 2) or abs(round(spend + ship + tax, 2) - grand) > 0.005 or said != grand:
        raise SystemExit(f"package {spend} + shipping {ship} + tax {tax} != estimated total {grand} (summary says {said})")
    if grand >= BUDGET_AMOUNT:
        raise SystemExit(f"estimated total {grand} is not under the {BUDGET} budget")


def build():
    shown_products = client_products()
    chunks = [shown_products[i:i + PER_PAGE] for i in range(0, len(shown_products), PER_PAGE)]
    total_pages = 1 + len(chunks)
    logo = logo_uri()
    brand = f'<img class="logo" src="{logo}" alt="{e(CLIENT)}">' if logo else f"<h1>{e(CLIENT)}</h1>"
    if len(PACKAGE) > 11:
        raise SystemExit(f"PACKAGE has {len(PACKAGE)} items; page 1 is laid out for at most 11")
    pkg_rows, pkg_spend = package_rows()
    pkg_grand = round(pkg_spend + EST_FREIGHT + round(TAX_RATE * (pkg_spend + EST_FREIGHT) + 1e-9, 2), 2)
    if pkg_spend > BUDGET_AMOUNT:
        raise SystemExit(f"package total {money(pkg_spend)} is over the {BUDGET} budget")
    cover = f"""
<div class="title">
  <div class="lead">
    {brand}
    <div class="doc">
      <h1>Promotional Merchandise</h1>
      <p class="sub">Product &amp; Pricing Overview</p>
    </div>
  </div>
  <dl class="meta">
    <div><dt>Prepared for</dt><dd>{e(CLIENT)}</dd></div>
    <div><dt>Prepared by</dt><dd>{e(PREPARED_BY)}</dd></div>
    <div><dt>Date</dt><dd>{e(DATE)}</dd></div>
    <div><dt>Product options</dt><dd>{len(shown_products)}</dd></div>
  </dl>
</div>
<section class="exec">
  <h3>Executive summary</h3>
  <p class="leadp">Our recommended package for the {e(BUDGET)} budget covers every item you prioritized. Giveaways are
  ordered in volume, where the per-piece price drops most; premium gifts stay at their minimums. Including estimated
  shipping and Georgia sales tax, the estimated total is {money(pkg_grand)}.</p>
  <div class="exec-grid">
    <table class="pkg">
      <thead><tr><th>Recommended package</th><th class="r">Qty.</th><th class="r">Each</th><th class="r">Total</th></tr></thead>
      <tbody>{pkg_rows}</tbody>
    </table>
    <div class="skip">
      <h4>Not recommended for this budget</h4>
      <ul>{skip_items()}</ul>
    </div>
  </div>
</section>
<h3 class="pl">All pricing</h3>
{price_list()}"""
    contact = f'<p class="contact">{e(CONTACT)}</p>' if CONTACT else ""
    closing = f"""
<section class="next">
  <h3>Next steps</h3>
  <p>Please review the product options and identify your preferred items and quantities. We will prepare a
  finalized quote based on your selections. Shipping is a conservative estimate and will be confirmed on the
  finalized quote.</p>
  {contact}
</section>"""
    pages = [page(cover, 1, total_pages, first=True)]
    n = 0
    for i, chunk in enumerate(chunks, 2):
        body = ""
        for p in chunk:
            n += 1
            body += card(n, p)
        if i == total_pages:
            body += closing
        pages.append(page(body, i, total_pages))
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
           f'<title>{e(CLIENT)} Product &amp; Pricing Overview</title><style>{CSS}</style></head>'
           f'<body>{"".join(pages)}</body></html>')
    check_recommendations(doc)
    OUT_HTML.write_text(doc, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shown = sum(len(p["photos"]) for p in shown_products)
    print(f"wrote {OUT_PDF.name}: {total_pages} pages, {len(shown_products)} products, {shown} photos")


if __name__ == "__main__":
    sys.exit(build())
