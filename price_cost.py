# Catalog price and our cost per tier, plus the setup / run charge used for the decoration shown in the PDF.
# Read from the "Ga power order" presentation in ESP+ on Oct 14 (presentation data: PriceGrids and Charges, Price and Cost).
# tiers: (first qty, price, cost). setup/run: (price, cost). run may be {first qty: (price, cost)}.
DATA = {
 "Collapsible Can Cooler": dict(sup="WBPromotion", tiers=[(100,1.282,0.641),(200,1.182,0.591),(250,1.092,0.546),(500,0.964,0.482),(1000,0.964,0.482),(2500,0.944,0.472)], setup=(50,25), run=(0,0), deco="Full color dye-sublimated, solid background (foam)"),
 "Slim Can Cooler": dict(sup="", tiers=[(100,0.98,0.588),(300,0.62,0.372),(500,0.61,0.366),(1000,0.60,0.36),(2500,0.598,0.359)], setup=(50,50), run=(0,0), deco="Silkscreen"),
 "2L Waterproof Dry Bag": dict(sup="", tiers=[(100,9.417,5.65),(300,9.117,5.47),(500,8.85,5.31),(1000,8.60,5.16)], setup=(50,50), run=(0,0), deco="Silkscreen"),
 "Basic Manicure Set": dict(sup="", tiers=[(250,2.92,1.752),(500,2.54,1.524),(1000,2.21,1.326),(2500,1.92,1.152)], setup=(40,32), run=(0,0), deco="Pad print"),
 "Deluxe First Aid Event Kit": dict(sup="", tiers=[(100,4.65,2.79),(250,4.55,2.73),(500,4.45,2.67),(1000,4.35,2.61)], setup=(55,44), run=(0,0), deco="Screen print"),
 "Sound Zone Wireless Earbuds": dict(sup="", tiers=[(10,46.89,28.134),(20,45.52,27.312),(50,44.19,26.514),(100,42.90,25.74)], setup=(50,40), run=(0,0), deco="Digibrite (full color)"),
 "Boxed Cleaner Kit": dict(sup="", tiers=[(100,4.75,2.85),(250,4.57,2.742),(500,4.33,2.598),(1000,3.93,2.358)], setup=(45,36), run=(0,0), deco="1-Color"),
 "Stainless Steel Cup": dict(sup="", tiers=[(50,3.72,2.232),(100,3.38,2.028),(250,3.13,1.878),(500,2.98,1.788),(1000,2.90,1.74)], setup=(50,35), run=(0,0), deco="Silkscreen"),
 "Premium Caddy Golf Towel": dict(sup="", tiers=[(50,20.99,12.594),(75,20.49,12.294),(150,19.99,11.994)], setup=(50,40), run=(0,0), deco="Screen print"),
 "Leatherman® Rev": dict(sup="", tiers=[(24,66.50,43.225),(48,65.50,42.575),(144,62.95,40.918)], setup=(70,56), run=(0,0), deco="Laser engraving"),
 "3-LED Mini Flashlight": dict(sup="", tiers=[(100,2.58,1.548),(200,1.84,1.104),(400,1.58,0.948),(1000,1.28,0.768),(3000,1.21,0.726)], setup=(0,0), run=(0,0), deco="1 color, 1 side (included)"),
 "Mobile Office Pencil Case": dict(sup="Gemline", tiers=[(65,7.12,4.272)], setup=(110,88), run=(1.25,1.00), deco="Multi-color print (full-color logo)"),
 "Neoprene Slim Can Cooler": dict(sup="WBPromotion", tiers=[(100,2.578,1.289),(200,2.238,1.119),(250,2.114,1.057),(500,2.098,1.049),(1000,2.078,1.039)], setup=(50,25), run=(0,0), deco="Full color dye-sublimated, black solid background (neoprene slim 12 oz)"),
 "3\" × 5\" Waterproof Notebook": dict(sup="", tiers=[(300,2.11,1.477),(500,1.64,1.148),(1000,1.34,0.938)], setup=(0,0), run=(0,0), deco="One color, one location (included)"),
 "Magnetic Wireless Power Bank": dict(sup="", tiers=[(100,33.95,20.37),(250,33.15,19.89),(500,32.333,19.40)], setup=(0,0), run=(0,0), deco="1 color, 1 side (included)"),
 "15 Oz. BruMate Muv Fashion Colors": dict(sup="", tiers=[(24,52.91,34.392),(48,46.01,29.907),(96,40.01,26.007)], setup=(45,36), run=(2.00,1.60), deco="Laser engrave"),
 "The Madelyn Cotton Canvas Tote Bag": dict(sup="", tiers=[(10,34.97,20.982),(20,30.41,18.246),(50,26.44,15.864),(100,22.99,13.794)], setup=(95,76), run=(0,0), deco="Transfer (full color)"),
 "Tres-Chic Metal Stylus Pen": dict(sup="", tiers=[(100,0.98,0.588),(500,0.96,0.576),(1000,0.94,0.564),(2500,0.92,0.552)], setup=(0,0), run=(0,0), deco="Laser engraving"),
 "Platinum Golf Kit": dict(sup="", tiers=[(25,56.99,34.194),(75,55.99,33.594),(150,54.99,32.994)], setup=(80,64), run=(0,0), deco="Full color"),
 "The Rebel Umbrella": dict(sup="Peerless Umbrella", tiers=[(25,23.20,13.92),(100,22.30,13.38),(250,21.90,13.14),(600,21.40,12.84)], setup=(156,124.8), run=(2.50,2.00), deco="4CP heat transfer (full color)"),
 "16 ft Locking Tape Measure": dict(sup="Gold Bond", tiers=[(250,6.25,3.75),(500,5.95,3.57),(750,5.65,3.39),(1000,5.35,3.21)], setup=(50,40), run=(0,0), deco="Full color digital print"),
 "Women's Ponytail Cap": dict(sup="Flyer Sourcing", tiers=[(100,9.75,5.85),(500,9.14,5.484),(1000,8.42,5.052)], setup=(50,35), run=(0,0), deco="Heat transfer"),
 # embroidery run charge drops by tier; ESP+ shows the 48+ cost (4.002 = 60%); later tiers assumed at the same 60%
 "Men's Relaxed Golf Cap": dict(sup="Direct Caps", tiers=[(48,6.583,3.95),(144,6.50,3.90),(576,6.417,3.85)], setup=(84,50.4), run={48:(6.67,4.002),144:(5.84,3.504),576:(5.00,3.00)}, deco="Embroidery up to 7k stitches"),
    # Alternatives added to the presentation Oct 14 (presentation ids 504089534, 504089484, 504089481, 504089283)
    "Large Canvas Boat Tote": dict(sup="Premium Imprint Gift Promotion Inc", tiers=[(25,18.58,11.148),(50,16.50,9.90),(100,15.50,9.30),(250,14.50,8.70)], setup=(50,35), run=(0,0), deco="Full color (setup covers full color, silkscreen, laser)"),
    "The Rebel Inverted Umbrella": dict(sup="I Promotion Pro Inc", tiers=[(25,20.75,12.45),(100,19.90,11.94),(250,19.55,11.73),(600,19.05,11.43)], setup=(60,60), run=(0,0), deco="Heat transfer (full color to be confirmed)"),
    "Two-Tone Inversion Umbrella": dict(sup="Brand It Inc", tiers=[(50,13.15,7.89),(100,12.587,7.552),(200,12.45,7.47),(500,6.05,3.63)], setup=(80,48), run=(0,0), deco="Heat transfer, full color"),
    "Full-Color Slim Can Cooler": dict(sup="WBPromotion", tiers=[(100,1.60,0.80),(200,1.48,0.74),(300,1.44,0.72),(500,1.34,0.67),(1000,1.22,0.61)], setup=(0,0), run=(0,0), deco="Full color, full-wrap background"),
}
