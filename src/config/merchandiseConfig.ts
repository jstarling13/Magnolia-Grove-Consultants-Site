/**
 * ============================================================================
 * MERCHANDISE — CATALOG + REQUEST FORM CONFIG
 * ============================================================================
 * Products are added here one at a time as real items are provided — never
 * fabricate a product, price, or image. Each product keeps the supplier's ESP catalog
 * price at every quantity break with NO markup; withAllInPricing (below) turns those into the
 * ALL-IN per-unit price shown to customers (catalog + setup + run charges + estimated ground
 * shipping, see src/lib/allInPricing.ts). Only sales tax is left out, so a customer never sees
 * one price on the site and a higher one on the quote. Profit is the catalog total minus the
 * ESP+ net cost and setup cost; the internal order email shows it per line.
 *
 * Quantity-break pricing: `tiers()` below takes [quantity, espPrice] pairs
 * straight from each product's ESP+ pricing table. Some products were
 * catalogued before quantity breaks were tracked and only have a single
 * tier — real data, just not the full ESP breakdown yet.
 *
 * `brand` groups the catalog: inside each product type the storefront shows one block
 * per brand (deepest assortment first), with unbranded "Essentials" items as the last
 * block (see groupByCategory and productTypes.ts).
 * ============================================================================
 */

import type { ImprintArea, MerchPriceTier, MerchProduct } from "@/types";
import {
  orderByTypeAndBrand,
  productTypeOf,
  summarizeTypes,
  type TypeSummary,
} from "./productTypes";
import colorImageMapJson from "./colorImages.json";
import colorImagesExtra1 from "./colorImages.extra1.json";
import colorImagesExtra2 from "./colorImages.extra2.json";
import colorImagesExtra4 from "./colorImages.extra4.json";
import colorImagesExtra5 from "./colorImages.extra5.json";
import colorImagesExtra6 from "./colorImages.extra6.json";
import colorImagesExtra7 from "./colorImages.extra7.json";
import colorImagesExtra8 from "./colorImages.extra8.json";
import colorImagesExtra9 from "./colorImages.extra9.json";
import colorImagesExtra3 from "./colorImages.extra3.json";
import colorImagesExtra10 from "./colorImages.extra10.json";
import colorImagesExtra11 from "./colorImages.extra11.json";
import colorImagesExtra12 from "./colorImages.extra12.json";
import colorImagesExtra13 from "./colorImages.extra13.json";
import colorImagesExtra14 from "./colorImages.extra14.json";
import colorImagesExtra15 from "./colorImages.extra15.json";
import colorImagesExtra16 from "./colorImages.extra16.json";
import colorImagesExtra17 from "./colorImages.extra17.json";
import colorImagesExtra18 from "./colorImages.extra18.json";
import colorImagesExtra19 from "./colorImages.extra19.json";
import colorImagesExtra20 from "./colorImages.extra20.json";
import colorImagesExtra21 from "./colorImages.extra21.json";
import colorImagesExtra22 from "./colorImages.extra22.json";
import colorImagesExtra23 from "./colorImages.extra23.json";
import colorImagesExtra24 from "./colorImages.extra24.json";
import colorImagesExtra25 from "./colorImages.extra25.json";
import colorImagesExtra26 from "./colorImages.extra26.json";
import colorImagesExtra27 from "./colorImages.extra27.json";
import colorImagesExtra28 from "./colorImages.extra28.json";
import colorImagesExtra29 from "./colorImages.extra29.json";
import colorImagesExtra30 from "./colorImages.extra30.json";
import colorImagesExtra31 from "./colorImages.extra31.json";
import colorImagesExtra32 from "./colorImages.extra32.json";
import colorImagesExtra33 from "./colorImages.extra33.json";
import colorImagesExtra34 from "./colorImages.extra34.json";
import colorImagesExtra35 from "./colorImages.extra35.json";
import colorImagesExtra36 from "./colorImages.extra36.json";
import colorImagesExtra37 from "./colorImages.extra37.json";
import colorImagesExtra38 from "./colorImages.extra38.json";
import colorImagesExtra39 from "./colorImages.extra39.json";
import colorImagesExtra40 from "./colorImages.extra40.json";
import colorImagesExtra41 from "./colorImages.extra41.json";
import colorImagesExtra42 from "./colorImages.extra42.json";
import colorImagesExtra43 from "./colorImages.extra43.json";
import colorImagesExtra44 from "./colorImages.extra44.json";
import colorImagesExtra45 from "./colorImages.extra45.json";
import colorImagesExtra46 from "./colorImages.extra46.json";
import colorImagesExtra47 from "./colorImages.extra47.json";
import colorImagesExtra48 from "./colorImages.extra48.json";
import colorImagesExtra49 from "./colorImages.extra49.json";
import colorImagesExtra50 from "./colorImages.extra50.json";
import colorImagesExtra51 from "./colorImages.extra51.json";
import colorImagesExtra52 from "./colorImages.extra52.json";
import colorImagesExtra53 from "./colorImages.extra53.json";
import colorImagesExtra54 from "./colorImages.extra54.json";
import colorImagesExtra55 from "./colorImages.extra55.json";
import colorImagesExtra56 from "./colorImages.extra56.json";
import colorImagesExtra57 from "./colorImages.extra57.json";
import colorImagesExtra58 from "./colorImages.extra58.json";
import colorImagesExtra59 from "./colorImages.extra59.json";
import colorImagesExtra60 from "./colorImages.extra60.json";
import colorImagesExtra61 from "./colorImages.extra61.json";
import colorImagesExtra62 from "./colorImages.extra62.json";
import colorImagesExtra63 from "./colorImages.extra63.json";
import colorImagesExtra64 from "./colorImages.extra64.json";
import colorImagesExtra65 from "./colorImages.extra65.json";
import importedProductsJson from "./importedProducts.json";
import hiddenProductsJson from "./hiddenProducts.json";
import photoReviewedJson from "./photoReviewed.json";
import colorsShownInPhotoJson from "./colorsShownInPhoto.json";
import priceNoteOverridesJson from "./priceNoteOverrides.json";
import imageOverridesJson from "./imageOverrides.json";
import productFeesJson from "./productFees.json";
import feeOverridesJson from "./feeOverrides.json";
import {
  PRICE_INCLUDES_NOTE,
  allInTiers,
  estimatedFees,
  type ProductPricing,
  type PublicFees,
} from "@/lib/allInPricing";

/**
 * Turns [quantity, ESP catalog price] pairs into catalog tiers. The catalog price is the
 * published quantity-break price with NO markup; withAllInPricing (below) turns these into
 * the all-in per-unit prices customers see.
 */
function tiers(pairs: [quantity: number, espPrice: number][]): MerchPriceTier[] {
  return pairs.map(([quantity, espPrice]) => ({ quantity, price: espPrice }));
}

export const merchandisePage = {
  eyebrow: "Merchandise",
  headline: "Campaign & Business Merchandise",
  subtitle:
    "Browse a few of our most-requested items below, or tell us what you're looking for — we can source almost anything through our supplier network.",
  requestEyebrow: "Don't See It?",
  requestHeadline: "Request Any Product",
  requestSubtitle:
    "Describe what you need — product type, quantity, budget, and deadline — and we'll source it and send back a quote.",
  deliveryEstimate:
    "Typical production is 2–3 weeks from art approval to delivery, depending on the item and quantity — we'll confirm your exact timeline before placing the order.",
  pricingDisclaimer: PRICE_INCLUDES_NOTE,
};

export const merchandiseCategories = [
  "Apparel",
  "Headwear",
  "Drinkware",
  "Bags",
  "Tech Accessories",
  "Office & Writing",
  "Event & Signage",
  "Knives & Tools",
  "Gifts & Entertaining",
  "Outdoor & Sports",
  "Health & Wellness",
  "Home & Decor",
  "Food & Treats",
  "Automotive",
  "Seasonal & Holiday",
  "Kids & Toys",
  "Awards & Recognition",
  "Print & Collateral",
  "Promo Giveaways",
  "Lanyards & Badges",
] as const;

// Real products sourced from live ESP+ search (espplus.com), September 2026.
// The numbers passed to tiers() are that product's ESP "Catalog Price" (the
// distributor selling price) at that quantity — never the raw supplier "Net
// Cost", which is not stored here. Each tier's `price` = clientPrice(that number).
const curatedProducts: MerchProduct[] = [
  {
    id: "nike-dri-fit-polo",
    name: "Nike Dri-FIT Micro Pique 2.0 Polo",
    category: "Apparel",
    brand: "Nike",
    description:
      "Moisture-wicking pique polo in Nike's Dri-FIT Micro Pique 2.0 style. Offered in 20 colors. Price per unit drops at 24 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 56.02],
      [24, 48.02],
    ]),
    image: "/images/merch/nike-dri-fit-polo.jpg",
    imageAlt: "Nike Dri-FIT Micro Pique 2.0 Polo",
    colors: [
      "Anthracite",
      "Black",
      "Blue Tint",
      "Brilliant Orange",
      "Cool Grey",
      "Court Purple",
      "Game Royal",
      "Gorge Green",
      "Gym Blue",
      "Lucid Green",
      "Mint",
      "Navy",
      "Team Red",
      "Tidal Blue",
      "University Red",
      "Urban Lilac",
      "Valor Blue",
      "Varsity Maize",
      "Vivid Pink",
      "White",
    ],
  },
  {
    id: "nike-therma-fit-quarter-zip-fleece",
    name: "Nike Therma-FIT 1/4-Zip Fleece",
    category: "Apparel",
    brand: "Nike",
    description:
      "Fleece quarter-zip pullover from Nike's Therma-FIT range. Offered in 6 colors. Price per unit drops at 12 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 68.767],
      [12, 62.1],
    ]),
    image: "/images/merch/nike-therma-fit-quarter-zip-fleece.jpg",
    imageAlt: "Nike Therma-FIT 1/4-Zip Fleece",
    colors: [
      "Team Anthracite",
      "Team Black",
      "Team Dark Green",
      "Team Navy",
      "Team Royal",
      "Team Scarlet",
    ],
  },
  {
    id: "adidas-performance-polo-mens",
    name: "Adidas Men's Performance Polo",
    category: "Apparel",
    brand: "Adidas",
    description: "Men's performance polo from Adidas. Offered in 14 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 39.5]]),
    image: "/images/merch/adidas-performance-polo-mens.jpg",
    imageAlt: "Adidas Men's Performance Polo",
    colors: [
      "Black",
      "Collegiate Green",
      "Collegiate Red",
      "Collegiate Royal",
      "Grey Three",
      "Navy",
      "White",
      "Collegiate Gold",
      "Collegiate Purple",
      "Maroon",
      "Orange",
      "Bliss Pink",
      "Clear Mint",
      "Team Light Blue",
    ],
  },
  {
    id: "adidas-performance-polo-womens",
    name: "Adidas Women's Performance Polo",
    category: "Apparel",
    brand: "Adidas",
    description:
      "Women's counterpart to our Adidas men's performance polo. Offered in 12 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 39.5]]),
    image: "/images/merch/adidas-performance-polo-womens.jpg",
    imageAlt: "Adidas Women's Performance Polo",
    colors: [
      "Black",
      "Collegiate Red",
      "Collegiate Royal",
      "Grey Three",
      "Navy",
      "White",
      "Collegiate Purple",
      "Maroon",
      "Collegiate Green",
      "Bliss Pink",
      "Clear Mint",
      "Team Light Blue",
    ],
  },
  {
    id: "adidas-ultimate365-quarter-zip-mens",
    name: "Adidas Men's Ultimate365 Lightweight Quarter-Zip Pullover",
    category: "Apparel",
    brand: "Adidas",
    description:
      "Men's lightweight quarter-zip pullover from Adidas, in the Ultimate365 style. Offered in 11 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 60.0]]),
    image: "/images/merch/adidas-ultimate365-quarter-zip-mens.jpg",
    imageAlt: "Adidas Men's Ultimate365 Lightweight Quarter-Zip Pullover",
    colors: [
      "Black",
      "Black Heather",
      "Collegiate Navy",
      "Collegiate Royal",
      "Grey Three",
      "Power Red",
      "White",
      "Blue Fusion",
      "Collegiate Green",
      "Grey Three Melange",
      "Onix",
    ],
  },
  {
    id: "adidas-spacer-quarter-zip-womens",
    name: "Adidas Women's Spacer Quarter-Zip Pullover",
    category: "Apparel",
    brand: "Adidas",
    description:
      "Women's counterpart to our Adidas men's quarter-zip pullover, in the Spacer style. Offered in 6 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 71.98]]),
    image: "/images/merch/adidas-spacer-quarter-zip-womens.jpg",
    imageAlt: "Adidas Women's Spacer Quarter-Zip Pullover",
    colors: ["Black", "Collegiate Navy", "Core White", "Grey Five", "Halo Blue", "Silver Pebble"],
  },
  {
    id: "under-armour-drive-midlayer-pullover",
    name: "Under Armour Men's Drive Midlayer Pullover",
    category: "Apparel",
    brand: "Under Armour",
    description:
      "Men's midlayer quarter-zip pullover from Under Armour, in the Drive style. Offered in 6 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 90.0]]),
    image: "/images/merch/under-armour-drive-midlayer-pullover.jpg",
    imageAlt: "Under Armour Men's Drive Midlayer Pullover",
    colors: [
      "Midnight Navy Heather",
      "Ceylon",
      "Castle Rock Heather",
      "Blue Haze",
      "Misty Sky Blue",
      "Seaspray",
    ],
  },
  {
    id: "brooks-brothers-mesh-polo-mens",
    name: "Brooks Brothers Mesh Pique Performance Polo",
    category: "Apparel",
    brand: "Brooks Brothers",
    description:
      "Mesh pique performance polo from Brooks Brothers. Offered in 6 colors. Price per unit drops at 36 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 51.383],
      [36, 44.717],
    ]),
    image: "/images/merch/brooks-brothers-mesh-polo-mens.jpg",
    imageAlt: "Brooks Brothers Mesh Pique Performance Polo",
    colors: ["Charter Blue", "Deep Black", "Navy Blazer", "Rich Red", "Soft Mint", "White"],
    colorImages: {
      "Navy Blazer": "/images/merch/brooks-brothers-mesh-polo-mens-navy-blazer.webp",
      "Deep Black": "/images/merch/brooks-brothers-mesh-polo-mens-deep-black.webp",
    },
  },
  {
    id: "brooks-brothers-mesh-polo-womens",
    name: "Brooks Brothers Women's Mesh Pique Performance Polo",
    category: "Apparel",
    brand: "Brooks Brothers",
    description:
      "Women's counterpart to our Brooks Brothers mesh pique performance polo. Offered in 5 colors. Price per unit drops at 36 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 51.383],
      [36, 44.717],
    ]),
    image: "/images/merch/brooks-brothers-mesh-polo-womens.jpg",
    imageAlt: "Brooks Brothers Women's Mesh Pique Performance Polo",
    colors: ["Charter Blue", "Deep Black", "Navy Blazer", "Soft Mint", "White"],
  },
  {
    id: "holderness-bourne-westland-pullover",
    name: "Holderness & Bourne The Westland Peached Pullover",
    category: "Apparel",
    brand: "Holderness & Bourne",
    description:
      "Peached-finish quarter-zip pullover from Holderness & Bourne, in The Westland style. Offered in 15 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 155.0]]),
    image: "/images/merch/holderness-bourne-westland-pullover.jpg",
    imageAlt: "Holderness & Bourne The Westland Peached Pullover",
    colors: [
      "Navy",
      "Charcoal",
      "Black",
      "Liberty Red",
      "Heathered Vista Blue",
      "Heathered Nectarine",
      "Heathered Vineyard",
      "Heathered Pacific Blue",
      "Heathered Cypress",
      "Heathered Driftwood",
      "Heathered Dune",
      "Heathered Windsor",
      "Heathered Palmetto",
      "Heathered Grape Bay",
      "Heathered Paget",
    ],
  },
  {
    id: "johnnie-o-sully-quarter-zip",
    name: "Johnnie-O Men's Sully Quarter-Zip Pullover Shirt",
    category: "Apparel",
    brand: "Johnnie-O",
    description:
      "Men's quarter-zip pullover shirt from Johnnie-O, in the Sully style. Offered in 14 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 138.0]]),
    image: "/images/merch/johnnie-o-sully-quarter-zip.jpg",
    imageAlt: "Johnnie-O Men's Sully Quarter-Zip Pullover Shirt",
    colors: [
      "Light Gray-Blue",
      "Helious Blue-Gray",
      "Black",
      "Laguna",
      "White",
      "Port",
      "Grizzly",
      "Sequoia",
      "Sapphire",
      "Breeze",
      "Bayou",
      "Heather Black",
      "Huckleberry",
      "Canyon",
    ],
  },
  {
    id: "peter-millar-galway-stretch-vest",
    name: "Peter Millar Galway Stretch Loop Terry Quarter-Zip Vest",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Stretch loop-terry quarter-zip vest from Peter Millar, in the Galway style. Offered in 4 colors. Price per unit drops at 12, 24 and 48 units. Priced at 6 units.",
    priceTiers: tiers([
      [6, 149.11],
      [12, 144.95],
      [24, 142.6],
      [48, 138.66],
    ]),
    image: "/images/merch/peter-millar-galway-stretch-vest.jpg",
    imageAlt: "Peter Millar Galway Stretch Loop Terry Quarter-Zip Vest",
    colors: ["Black", "Iron", "White", "Navy"],
    colorImages: {
      Black: "/images/merch/peter-millar-galway-vest-black.webp",
      Iron: "/images/merch/peter-millar-galway-vest-iron.webp",
      White: "/images/merch/peter-millar-galway-vest-white.webp",
      Navy: "/images/merch/peter-millar-galway-vest-navy.webp",
    },
  },
  {
    id: "peter-millar-essex-vest",
    name: "Peter Millar Men's Essex Vest",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Men's quilted vest from Peter Millar, in the Essex style. Offered in 3 colors. Price per unit drops at 12, 24 and 48 units. Priced at 6 units.",
    priceTiers: tiers([
      [6, 272.32],
      [12, 265.16],
      [24, 261.36],
      [48, 254.62],
    ]),
    image: "/images/merch/peter-millar-essex-vest.jpg",
    imageAlt: "Peter Millar Men's Essex Vest",
    colors: ["Black", "Dark Olive", "Navy"],
    colorImages: {
      Black: "/images/merch/peter-millar-essex-vest-black.webp",
      "Dark Olive": "/images/merch/peter-millar-essex-vest-dark-olive.webp",
      Navy: "/images/merch/peter-millar-essex-vest-navy.webp",
    },
  },
  {
    id: "peter-millar-pine-performance-hoodie",
    name: "Men's Peter Millar Pine Performance Hoodie",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Men's performance hoodie from Peter Millar, in the Pine style. Offered in 7 colors. Priced at 6 units.",
    priceTiers: tiers([[6, 150.0]]),
    image: "/images/merch/peter-millar-pine-performance-hoodie.jpg",
    imageAlt: "Men's Peter Millar Pine Performance Hoodie",
    colors: ["Black", "Navy", "White", "Gale Grey", "Red 3", "Fresh Mint", "Sport Navy"],
    colorImages: {
      Black: "/images/merch/peter-millar-pine-hoodie-black.webp",
      Navy: "/images/merch/peter-millar-pine-hoodie-navy.webp",
      White: "/images/merch/peter-millar-pine-hoodie-white.webp",
      "Gale Grey": "/images/merch/peter-millar-pine-hoodie-gale-grey.webp",
      "Red 3": "/images/merch/peter-millar-pine-hoodie-red3.webp",
      "Fresh Mint": "/images/merch/peter-millar-pine-hoodie-fresh-mint.webp",
      "Sport Navy": "/images/merch/peter-millar-pine-hoodie-sport-navy.webp",
    },
  },
  {
    id: "peter-millar-perth-quarter-zip-mens",
    name: "Peter Millar Men's Perth Performance Quarter-Zip",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Men's performance quarter-zip from Peter Millar, in the Perth style. Offered in 8 colors. Priced at 6 units.",
    priceTiers: tiers([[6, 145.0]]),
    image: "/images/merch/peter-millar-perth-quarter-zip-mens.jpg",
    imageAlt: "Peter Millar Men's Perth Performance Quarter-Zip",
    colors: ["Black", "British Grey", "Cottage Blue", "Iron", "Navy", "White", "Red 3", "Blue 3"],
    colorImages: {
      Black: "/images/merch/peter-millar-perth-qz-mens-black.webp",
      "British Grey": "/images/merch/peter-millar-perth-qz-mens-british-grey.webp",
      "Cottage Blue": "/images/merch/peter-millar-perth-qz-mens-cottage-blue.webp",
      Iron: "/images/merch/peter-millar-perth-qz-mens-iron.webp",
      Navy: "/images/merch/peter-millar-perth-qz-mens-navy.webp",
      White: "/images/merch/peter-millar-perth-qz-mens-white.webp",
      "Red 3": "/images/merch/peter-millar-perth-qz-mens-red3.webp",
      "Blue 3": "/images/merch/peter-millar-perth-qz-mens-blue3.webp",
    },
  },
  {
    id: "peter-millar-perth-quarter-zip-womens",
    name: "Peter Millar Women's Perth Performance Quarter-Zip",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Women's counterpart to our Peter Millar Perth performance quarter-zip. Offered in 6 colors. Priced at 6 units.",
    priceTiers: tiers([[6, 145.0]]),
    image: "/images/merch/peter-millar-perth-quarter-zip-womens.jpg",
    imageAlt: "Peter Millar Women's Perth Performance Quarter-Zip",
    colors: ["Black", "Navy", "White", "Red 3", "Pine Brook", "Rainwater"],
    colorImages: {
      Black: "/images/merch/peter-millar-perth-qz-womens-black.webp",
      Navy: "/images/merch/peter-millar-perth-qz-womens-navy.webp",
      White: "/images/merch/peter-millar-perth-qz-womens-white.webp",
      "Red 3": "/images/merch/peter-millar-perth-qz-womens-red3.webp",
      "Pine Brook": "/images/merch/peter-millar-perth-qz-womens-pine-brook.webp",
      Rainwater: "/images/merch/peter-millar-perth-qz-womens-rainwater.webp",
    },
  },
  {
    id: "peter-millar-jubilee-striped-polo",
    name: "Peter Millar Men's Jubilee Striped Polo",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Men's striped polo from Peter Millar, in the Jubilee style. Offered in 5 colors. Priced at 6 units.",
    priceTiers: tiers([[6, 115.0]]),
    image: "/images/merch/peter-millar-jubilee-striped-polo.jpg",
    imageAlt: "Peter Millar Men's Jubilee Striped Polo",
    colors: ["Black", "Navy", "Cottage Blue", "Iron", "Red Coral"],
    colorImages: {
      Black: "/images/merch/peter-millar-jubilee-polo-black.webp",
      Navy: "/images/merch/peter-millar-jubilee-polo-navy.webp",
      "Cottage Blue": "/images/merch/peter-millar-jubilee-polo-cottage-blue.webp",
      Iron: "/images/merch/peter-millar-jubilee-polo-iron.webp",
      "Red Coral": "/images/merch/peter-millar-jubilee-polo-red-coral.webp",
    },
  },
  {
    id: "peter-millar-hales-polo",
    name: "Peter Millar Hales Performance Short Sleeve Jersey Polo",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Performance short-sleeve jersey polo from Peter Millar, in the Hales style. Offered in 2 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 115.0]]),
    image: "/images/merch/peter-millar-hales-polo.jpg",
    imageAlt: "Peter Millar Hales Performance Short Sleeve Jersey Polo",
    colors: ["Cottage Blue", "Navy"],
    colorImages: {
      "Cottage Blue": "/images/merch/peter-millar-hales-polo-cottage-blue.webp",
      Navy: "/images/merch/peter-millar-hales-polo-navy.webp",
    },
  },
  {
    id: "peter-millar-polo-mens",
    name: "Peter Millar Men's Solid Performance Polo",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Men's solid performance polo from Peter Millar. Offered in 5 colors. Priced at 6 units.",
    priceTiers: tiers([[6, 105.0]]),
    image: "/images/merch/peter-millar-polo-mens.jpg",
    imageAlt: "Peter Millar Men's Solid Performance Polo",
    colors: ["Black", "Cottage Blue", "Navy", "White", "Iron"],
    colorImages: {
      Black: "/images/merch/peter-millar-solid-polo-mens-black.webp",
      "Cottage Blue": "/images/merch/peter-millar-solid-polo-mens-cottage-blue.webp",
      Navy: "/images/merch/peter-millar-solid-polo-mens-navy.webp",
      White: "/images/merch/peter-millar-solid-polo-mens-white.webp",
      Iron: "/images/merch/peter-millar-solid-polo-mens-iron.webp",
    },
  },
  {
    id: "peter-millar-polo-womens",
    name: "Peter Millar Women's Short Sleeve Button Polo",
    category: "Apparel",
    brand: "Peter Millar",
    description:
      "Women's short-sleeve button polo, the counterpart to our Peter Millar men's polo. Offered in 3 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 115.0]]),
    image: "/images/merch/peter-millar-polo-womens.jpg",
    imageAlt: "Peter Millar Women's Short Sleeve Button Polo",
    colors: ["Black", "Navy", "White"],
    colorImages: {
      Black: "/images/merch/peter-millar-solid-polo-womens-black.webp",
      Navy: "/images/merch/peter-millar-solid-polo-womens-navy.webp",
      White: "/images/merch/peter-millar-solid-polo-womens-white.webp",
    },
  },
  {
    id: "callaway-lightweight-quarter-zip",
    name: "Callaway Men's Lightweight 1/4 Zip Pullover",
    category: "Apparel",
    brand: "Callaway",
    description:
      "Men's lightweight 1/4 zip pullover from Callaway. Offered in 3 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 90.0]]),
    image: "/images/merch/callaway-lightweight-quarter-zip.jpg",
    imageAlt: "Callaway Men's Lightweight 1/4 Zip Pullover",
    colors: ["Black", "Coastal Fjord", "Tradewinds"],
  },
  {
    id: "storm-creek-front-runner-vest-mens",
    name: "Storm Creek Men's Front Runner 120 GSM Insulated Vest",
    category: "Apparel",
    brand: "Storm Creek",
    description:
      "Men's 120 GSM insulated vest from Storm Creek, in the Front Runner style. Offered in 4 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 90.0]]),
    image: "/images/merch/storm-creek-front-runner-vest-mens.jpg",
    imageAlt: "Storm Creek Men's Front Runner 120 GSM Insulated Vest",
    colors: ["Titanium Gray", "Black", "Navy Blue", "Jet Gray-Black"],
  },
  {
    id: "storm-creek-front-runner-vest-womens",
    name: "Storm Creek Women's Front Runner 120 GSM Insulated Vest",
    category: "Apparel",
    brand: "Storm Creek",
    description:
      "Women's counterpart to our Storm Creek insulated vest, in the Front Runner 120 GSM style. Offered in 6 colors. Priced at 1 unit.",
    priceTiers: tiers([[1, 90.0]]),
    image: "/images/merch/storm-creek-front-runner-vest-womens.jpg",
    imageAlt: "Storm Creek Women's Front Runner 120 GSM Insulated Vest",
    colors: ["Black", "Platinum Gray", "Navy Blue", "White", "Jet Gray-Black", "Titanium Gray"],
  },
  {
    id: "imperial-original-performance-cap",
    name: "Imperial The Original Performance Cap",
    category: "Headwear",
    brand: "Imperial",
    description:
      "Performance cap from Imperial, in The Original style. Offered in 33 colors. Price per unit drops at 12 and 72 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 20.33],
      [12, 19.5],
      [72, 19.17],
    ]),
    image: "/images/merch/imperial-original-performance-cap.jpg",
    imageAlt: "Imperial The Original Performance Cap",
    colors: [
      "Green",
      "Azure Blue",
      "Black",
      "Cobalt",
      "Pacific Blue",
      "Dark Gray",
      "Khaki",
      "Red Pepper",
      "Forest",
      "Light Blue",
      "True Navy",
      "Frost Gray",
      "Light Pink",
      "White",
      "Aqua",
      "Breaker Blue",
      "Cardinal",
      "Fog",
      "Lavender",
      "Olive",
      "Orange",
      "Petrol",
      "Putty",
      "Robin's Egg",
      "Sea Glass",
      "Laurel Green",
      "Macaroon",
      "Walnut",
      "Buckthorn Brown",
      "Peach",
      "Winter Green",
      "True Royal",
      "True Red",
    ],
  },
  {
    id: "gildan-ultra-cotton-tshirt",
    name: "Gildan Ultra Cotton T-Shirt",
    category: "Apparel",
    brand: "Gildan",
    description:
      "Cotton t-shirt from Gildan, in the Ultra Cotton style. Offered in 60 colors. Price per unit drops at 144, 288, 576, 1008 and 2016 units. Priced at 72 units.",
    priceTiers: tiers([
      [72, 9.05],
      [144, 8.15],
      [288, 7.59],
      [576, 6.89],
      [1008, 6.49],
      [2016, 5.89],
    ]),
    image: "/images/merch/gildan-ultra-cotton-tshirt.jpg",
    imageAlt: "Gildan Ultra Cotton T-Shirt",
    colors: [
      "Ash",
      "Azalea",
      "Black",
      "Carolina Blue",
      "Charcoal",
      "Cherry Red",
      "Daisy",
      "Dark Chocolate",
      "Heather Cardinal",
      "Heather Indigo",
      "Heliconia",
      "Indigo Blue",
      "Iris",
      "Irish Green",
      "Kelly Green",
      "Kiwi",
      "Light Blue",
      "Light Pink",
      "Lime",
      "Maroon",
      "Metro Blue",
      "Military Green",
      "Natural",
      "Navy",
      "Olive",
      "Orange",
      "Orchid",
      "Pistachio",
      "Prairie Dust",
      "Purple",
      "Red",
      "Royal",
      "Safety Orange",
      "Sand",
      "Sapphire",
      "Sky",
      "Sport Gray",
      "Stone Blue",
      "Tan",
      "Tangerine",
      "Texas Orange",
      "Vegas Gold",
      "White",
      "Antique Cherry Red",
      "Antique Irish Green",
      "Antique Royal",
      "Blue Dusk",
      "Cardinal Red",
      "Dark Heather",
      "Forest Green",
      "Gold",
      "Heather Navy",
      "Heather Sapphire",
      "Ice Gray",
      "Jade Dome",
      "Safety Green",
      "Safety Pink",
      "Cornsilk",
      "Galapagos Blue",
      "Mint Green",
    ],
  },
  {
    id: "6panel-upf-stretch-cap",
    name: "6-Panel UPF 50+ Cool Comfort Stretch Cap",
    category: "Headwear",
    brand: "Essentials",
    description:
      "Structured, stretch-fit 6-panel performance cap with UPF 50+. Offered in 7 colors. Price per unit drops at 144, 288, 576 and 1296 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 12.7],
      [144, 12.6],
      [288, 12.5],
      [576, 12.4],
      [1296, 12.3],
    ]),
    image: "/images/merch/6panel-upf-stretch-cap.jpg",
    imageAlt: "6-Panel UPF 50+ Cool Comfort Stretch Cap",
    colors: ["Black", "Navy", "Red", "Royal", "Charcoal Gray", "White", "Neon Orange"],
  },
  {
    id: "6panel-premium-relaxed-golf-cap",
    name: "6 Panel Premium Relaxed Golf Cap",
    category: "Headwear",
    brand: "Essentials",
    description:
      "Relaxed-fit 6-panel golf dad cap. Offered in 20 colors. Price per unit drops at 48, 144, 576 and 1008 units. Priced at 12 units.",
    priceTiers: tiers([
      [12, 7.5],
      [48, 7.417],
      [144, 7.333],
      [576, 7.25],
      [1008, 7.167],
    ]),
    image: "/images/merch/6panel-premium-relaxed-golf-cap.jpg",
    imageAlt: "6 Panel Premium Relaxed Golf Cap",
    colors: [
      "Black",
      "Brown",
      "Royal",
      "Burgundy",
      "Dark Green",
      "Gold",
      "Kelly Green",
      "Khaki",
      "Light Blue",
      "Navy",
      "Olive",
      "Orange",
      "Pink",
      "Red",
      "Tie Dyed Pink",
      "Tie Dyed Navy",
      "Yellow",
      "Stone",
      "Sky Blue",
      "White",
    ],
  },
  {
    id: "summit-sweater-fleece-vest-mens",
    name: "Summit Sweater-Fleece Vest",
    category: "Apparel",
    brand: "Essentials",
    description:
      "Heathered sweater-fleece vest, in the Summit style. Offered in Iceberg. Price per unit drops at 12 and 96 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 74.6],
      [12, 70.3],
      [96, 65.98],
    ]),
    image: "/images/merch/summit-sweater-fleece-vest-mens.jpg",
    imageAlt: "Summit Sweater-Fleece Vest",
    colors: ["Iceberg"],
  },
  {
    id: "summit-sweater-fleece-vest-womens",
    name: "Women's Summit Sweater Fleece Blocked Vest",
    category: "Apparel",
    brand: "Essentials",
    description:
      "Women's color-blocked counterpart to our Summit sweater-fleece vest. Offered in 2 colors. Price per unit drops at 12 and 96 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 75.7],
      [12, 71.3],
      [96, 66.98],
    ]),
    image: "/images/merch/summit-sweater-fleece-vest-womens.jpg",
    imageAlt: "Women's Summit Sweater Fleece Blocked Vest",
    colors: ["Iceberg Heather/Black", "Iceberg Heather/Navy"],
  },
  {
    id: "zen-quarter-zip-pullover",
    name: "Zen Quarter-Zip Pullover",
    category: "Apparel",
    brand: "Essentials",
    description:
      "Layered quarter-zip pullover, in the Zen style. Offered in 10 colors. Price per unit drops at 12 and 96 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 65.8],
      [12, 61.9],
      [96, 57.98],
    ]),
    image: "/images/merch/zen-quarter-zip-pullover.jpg",
    imageAlt: "Zen Quarter-Zip Pullover",
    colors: [
      "Black",
      "Carolina Blue",
      "Dark Grey",
      "Deep Maroon",
      "Navy",
      "Orange",
      "Purple",
      "Royal",
      "Silver",
      "Sport Red",
    ],
  },
  {
    id: "mesa-vest",
    name: "Mesa Vest",
    category: "Apparel",
    brand: "Essentials",
    description:
      "Quilted insulated vest, in the Mesa style. Offered in 5 colors. Price per unit drops at 12 and 96 units. Priced at 1 unit.",
    priceTiers: tiers([
      [1, 59.2],
      [12, 55.6],
      [96, 51.98],
    ]),
    image: "/images/merch/mesa-vest.jpg",
    imageAlt: "Mesa Vest",
    colors: ["Black", "Dark Grey", "Loden Green", "Saddle", "True Navy"],
  },
  {
    id: "owala-freesip-bottle-24oz",
    name: "24 oz Owala Freesip Insulated Bottle",
    category: "Drinkware",
    brand: "Owala",
    description:
      "Double-wall stainless steel 24 oz bottle with a flip straw and handle, from Owala's Freesip range. Price per unit drops at 72 and 144 units. Priced at 24 units.",
    priceTiers: tiers([
      [24, 39.99],
      [72, 37.99],
      [144, 35.99],
    ]),
    image: "/images/merch/owala-freesip-24oz.jpg",
    imageAlt: "24 oz Owala Freesip Insulated Bottle",
    colors: [
      "Shy Marshmallow",
      "Very Very Dark",
      "Sugar High",
      "Coastal Mist",
      "Blue Oasis",
      "Calm Waters",
      "Rock On",
      "Green House",
      "Read My Lips",
      "Out Of The Blue",
      "Blue Steel",
      "Nailed It",
    ],
  },
  {
    id: "polar-30oz-tumbler",
    name: "Polar 30 oz. Stainless Steel Tumbler",
    category: "Drinkware",
    brand: "Essentials",
    description:
      "Vacuum-insulated 30 oz stainless steel tumbler, in the Polar style. Offered in 4 colors. Price per unit drops at 50, 100, 250 and 500 units. Priced at 25 units.",
    priceTiers: tiers([
      [25, 14.2],
      [50, 12.7],
      [100, 12.0],
      [250, 11.85],
      [500, 11.7],
    ]),
    image: "/images/merch/polar-30oz-tumbler.jpg",
    imageAlt: "Polar 30 oz. Stainless Steel Tumbler",
    colors: ["Silver", "Black", "White", "Navy Blue"],
  },
  {
    id: "insulated-travel-mug-16oz",
    name: "16 oz. Insulated Stainless Steel Travel Mug",
    category: "Drinkware",
    brand: "Essentials",
    description:
      "Insulated 16 oz stainless steel travel mug. Offered in 9 colors. Price per unit drops at 250, 500, 1000 and 2500 units. Priced at 100 units.",
    priceTiers: tiers([
      [100, 5.51],
      [250, 5.39],
      [500, 4.98],
      [1000, 4.66],
      [2500, 4.12],
    ]),
    image: "/images/merch/insulated-travel-mug-16oz.jpg",
    imageAlt: "16 oz. Insulated Stainless Steel Travel Mug",
    colors: ["Black", "Blue", "Green", "Lime Green", "Orange", "Pink", "Purple", "Red", "Yellow"],
  },
  {
    id: "ceramic-mug-11oz",
    name: "11 oz. Traditional Ceramic Mug",
    category: "Drinkware",
    brand: "Essentials",
    description:
      "Classic 11 oz traditional ceramic coffee mug. Offered in 15 colors. Price per unit drops at 144, 288, 576, 1008 and 2016 units. Priced at 72 units.",
    priceTiers: tiers([
      [72, 3.67],
      [144, 3.14],
      [288, 2.73],
      [576, 2.7],
      [1008, 2.35],
      [2016, 1.65],
    ]),
    image: "/images/merch/ceramic-mug-11oz.jpg",
    imageAlt: "11 oz. Traditional Ceramic Mug",
    colors: [
      "Almond",
      "Black",
      "Brown",
      "Cobalt Blue",
      "Grey",
      "Lime Green",
      "Maroon",
      "Orange",
      "Pink",
      "Teal",
      "White",
      "Yellow",
      "Green",
      "Purple",
      "Red",
    ],
  },
  {
    id: "samsonite-weekender-duffel",
    name: "Samsonite Better Than Basic Weekender",
    category: "Bags",
    brand: "Samsonite",
    description:
      "Weekender duffel bag from Samsonite, in the Better Than Basic style. Offered in 2 colors. Price per unit drops at 25, 50 and 100 units. Priced at 6 units.",
    priceTiers: tiers([
      [6, 165.5],
      [25, 141.94],
      [50, 114.38],
      [100, 109.98],
    ]),
    image: "/images/merch/samsonite-weekender-duffel.jpg",
    imageAlt: "Samsonite Better Than Basic Weekender",
    colors: ["Black", "Limestone"],
  },
  {
    id: "fletcher-rpet-laptop-backpack",
    name: "Fletcher Recycled rPET Laptop Backpack",
    category: "Bags",
    brand: "Essentials",
    description:
      "Recycled rPET laptop backpack, in the Fletcher style. Offered in 2 colors. Price per unit drops at 25, 50 and 100 units. Priced at 12 units.",
    priceTiers: tiers([
      [12, 48.59],
      [25, 41.67],
      [50, 36.38],
      [100, 34.98],
    ]),
    image: "/images/merch/fletcher-rpet-laptop-backpack.jpg",
    imageAlt: "Fletcher Recycled rPET Laptop Backpack",
    colors: ["Black Sand", "Navy Heather"],
  },
  {
    id: "cotton-canvas-tote-7oz",
    name: "7 oz. Cotton Canvas Tote Bag",
    category: "Bags",
    brand: "Essentials",
    description:
      '15" x 16" tote bag in 7 oz cotton canvas. Offered in 5 colors. Price per unit drops at 250, 500, 1000 and 2500 units. Priced at 100 units.',
    priceTiers: tiers([
      [100, 2.9],
      [250, 2.84],
      [500, 2.77],
      [1000, 2.7],
      [2500, 2.61],
    ]),
    image: "/images/merch/cotton-canvas-tote-7oz.jpg",
    imageAlt: "7 oz. Cotton Canvas Tote Bag",
    colors: ["Natural", "Black", "Navy Blue", "Royal Blue", "Red"],
  },
  {
    id: "non-woven-recycled-tote",
    name: "Large Non-Woven Recycled Tote",
    category: "Bags",
    brand: "Essentials",
    description:
      "Large recycled non-woven tote. Offered in 13 colors. Price per unit drops at 250, 500, 1000 and 2500 units. Priced at 100 units.",
    priceTiers: tiers([
      [100, 2.15],
      [250, 2],
      [500, 1.95],
      [1000, 1.82],
      [2500, 1.56],
    ]),
    image: "/images/merch/non-woven-recycled-tote.jpg",
    imageAlt: "Large Non-Woven Recycled Tote",
    colors: [
      "Black",
      "Burgundy",
      "Hunter Green",
      "Lime Green",
      "Navy Blue",
      "Orange",
      "Pink",
      "Reflex Blue",
      "Purple",
      "Red",
      "Teal",
      "Gray",
      "White",
    ],
  },
  {
    id: "gusset-shopping-tote",
    name: "Gusseted Shopping Tote",
    category: "Bags",
    brand: "Essentials",
    description:
      'Gusseted shopping tote, 10.5"w x 11.75"h with an 8" gusset. Offered in 7 colors. Price per unit drops at 250, 500, 1000 and 2500 units. Priced at 150 units.',
    priceTiers: tiers([
      [150, 5.12],
      [250, 4.78],
      [500, 4.47],
      [1000, 4.18],
      [2500, 3.91],
    ]),
    image: "/images/merch/gusset-shopping-tote.jpg",
    imageAlt: "Gusseted Shopping Tote",
    colors: ["Black", "Lime", "Orange", "Purple", "Royal Blue", "Red", "Cream"],
  },
  {
    id: "non-woven-drawstring-backpack",
    name: "Non-Woven Drawstring Backpack",
    category: "Bags",
    brand: "Essentials",
    description:
      "Lightweight non-woven drawstring backpack. Offered in 10 colors. Price per unit drops at 250, 500, 1000 and 2500 units. Priced at 150 units.",
    priceTiers: tiers([
      [150, 1.79],
      [250, 1.69],
      [500, 1.59],
      [1000, 1.49],
      [2500, 1.39],
    ]),
    image: "/images/merch/non-woven-drawstring-backpack.jpg",
    imageAlt: "Non-Woven Drawstring Backpack",
    colors: [
      "Black",
      "Hunter Green",
      "Lime",
      "Orange",
      "Pink",
      "Purple",
      "Royal Blue",
      "White",
      "Yellow",
      "Red",
    ],
  },
  {
    id: "magsafe-power-bank-10000mah",
    name: "10,000mAh MagSafe Power Bank",
    category: "Tech Accessories",
    brand: "Essentials",
    description:
      "Wired and wireless MagSafe-compatible power bank with 10,000mAh capacity. Offered in 4 colors. Price per unit drops at 400, 1000, 2000 and 4000 units. Priced at 100 units.",
    priceTiers: tiers([
      [100, 22.133],
      [400, 21.267],
      [1000, 20.417],
      [2000, 19.567],
      [4000, 17.417],
    ]),
    image: "/images/merch/magsafe-power-bank.jpg",
    imageAlt: "10,000mAh MagSafe Power Bank",
    colors: ["Black", "White", "Blue", "Pink"],
  },
  {
    id: "micro-mag-bluetooth-speaker",
    name: "Micro Mag Magnetic Bluetooth Speaker",
    category: "Tech Accessories",
    brand: "Essentials",
    description:
      "Compact magnetic Bluetooth speaker that clips to any metal surface. Offered in Black. Price per unit drops at 120, 210, 310 and 400 units. Priced at 25 units.",
    priceTiers: tiers([
      [25, 20.13],
      [120, 19.33],
      [210, 18.53],
      [310, 17.73],
      [400, 15.98],
    ]),
    image: "/images/merch/micro-mag-bluetooth-speaker.jpg",
    imageAlt: "Micro Mag Magnetic Bluetooth Speaker",
    colors: ["Black"],
  },
  {
    id: "wireless-charging-pad",
    name: "Wireless Phone Charging Pad",
    category: "Tech Accessories",
    brand: "Essentials",
    description:
      "Wireless phone charging pad. Offered in Red. Price per unit drops at 100, 250, 500 and 1000 units. Priced at 50 units.",
    priceTiers: tiers([
      [50, 18.27],
      [100, 15.89],
      [250, 13.82],
      [500, 12.02],
      [1000, 10.45],
    ]),
    image: "/images/merch/wireless-charging-pad.jpg",
    imageAlt: "Wireless Phone Charging Pad",
    colors: ["Red"],
  },
  {
    id: "classic-swivel-usb-drive",
    name: "Classic Swivel USB Flash Drive",
    category: "Tech Accessories",
    brand: "Essentials",
    description:
      "Classic swivel USB flash drive. Offered in 21 colors. Price per unit drops at 100, 200, 300 and 500 units. Priced at 50 units.",
    priceTiers: tiers([
      [50, 5.7],
      [100, 3.77],
      [200, 3.68],
      [300, 2.4],
      [500, 2.07],
    ]),
    image: "/images/merch/classic-swivel-usb-drive.jpg",
    imageAlt: "Classic Swivel USB Flash Drive",
    colors: [
      "Black",
      "Blue",
      "Royal Blue",
      "Navy Blue",
      "Light Blue",
      "Green",
      "Green (Emerald)",
      "Green (Forest)",
      "Orange",
      "Orange (Deep)",
      "Pearl Blue",
      "Purple",
      "Red",
      "Red (Cherry)",
      "Red (Maroon)",
      "Reflex Blue",
      "White",
      "Yellow",
      "Custom Shell Colors",
      "Silver",
      "Cola Red",
    ],
  },
  {
    id: "neoprene-laptop-sleeve",
    name: "Slim Reversible Neoprene Laptop Sleeve",
    category: "Tech Accessories",
    brand: "Essentials",
    description:
      'Slim 14" reversible neoprene laptop sleeve. Price per unit drops at 300, 500, 1000, 3000 and 5000 units. Priced at 100 units.',
    priceTiers: tiers([
      [100, 3.917],
      [300, 3.583],
      [500, 3.55],
      [1000, 3.4],
      [3000, 3.35],
      [5000, 3.317],
    ]),
    image: "/images/merch/neoprene-laptop-sleeve.jpg",
    imageAlt: "Slim Reversible Neoprene Laptop Sleeve",
    colors: [
      "Bright Black",
      "Bright Blue",
      "Camouflage White",
      "Camouflage Yellow",
      "Metallic Pink",
      "Medium Gray",
    ],
  },
  {
    id: "the-decision-maker-padfolio",
    name: "The Decision Maker Leather Padfolio",
    category: "Office & Writing",
    brand: "Essentials",
    description:
      "Leather-look padfolio sized for briefings and client meetings. Offered in 3 colors. Price per unit drops at 25, 50, 100 and 250 units. Priced at 12 units.",
    priceTiers: tiers([
      [12, 49.95],
      [25, 49.0],
      [50, 42.5],
      [100, 41.5],
      [250, 36.25],
    ]),
    image: "/images/merch/the-decision-maker-padfolio.jpg",
    imageAlt: "The Decision Maker Leather Padfolio",
    colors: ["Black", "Brown", "Navy"],
  },
  {
    id: "textured-linen-notebook",
    name: "Textured Linen Notebook",
    category: "Office & Writing",
    brand: "Essentials",
    description:
      "Linen-textured journal. Offered in 6 colors. Price per unit drops at 300 and 500 units. Priced at 100 units.",
    priceTiers: tiers([
      [100, 6.989],
      [300, 6.579],
      [500, 5.519],
    ]),
    image: "/images/merch/textured-linen-notebook.jpg",
    imageAlt: "Textured Linen Notebook",
    colors: ["Black", "Green", "Gray", "Blue", "Orange", "Pink"],
  },
  {
    id: "classic-hardcover-notebook",
    name: "Classic Hard Cover Notebook",
    category: "Office & Writing",
    brand: "Essentials",
    description:
      "Classic hard cover notebook. Offered in Black. Price per unit drops at 200, 500, 1000 and 2000 units. Priced at 50 units.",
    priceTiers: tiers([
      [50, 13.317],
      [200, 11.483],
      [500, 10.683],
      [1000, 9.883],
      [2000, 7.5],
    ]),
    image: "/images/merch/classic-hardcover-notebook.jpg",
    imageAlt: "Classic Hard Cover Notebook",
    colors: ["Black"],
  },
  {
    id: "retractable-banner-stand",
    name: '32" x 79" Retractable Banner Stand',
    category: "Event & Signage",
    brand: "Essentials",
    description:
      'Full-size 32" x 79" retractable banner stand. Printed in full color. Priced at 1 unit.',
    priceTiers: tiers([[1, 354.9]]),
    image: "/images/merch/retractable-banner-stand.jpg",
    imageAlt: "32 by 79 inch Retractable Banner Stand",
    colors: ["Custom (full-color print)"],
  },
  {
    id: "silkscreen-lanyard",
    name: '3/4" Silkscreen Breakaway Lanyard',
    category: "Lanyards & Badges",
    brand: "Essentials",
    description:
      '3/4" breakaway safety lanyard with a silkscreen imprint. Offered in 9 colors. Priced at 150 units.',
    priceTiers: tiers([[150, 1.75]]),
    image: "/images/merch/silkscreen-lanyard.jpg",
    imageAlt: "3/4-inch Silkscreen Breakaway Lanyard",
    colors: ["Black", "White", "Navy", "Yellow", "Red", "Green", "Royal", "Orange", "Lime"],
  },
  {
    id: "buck-bantam-285-blw-lockback-knife",
    name: "Buck Bantam 285 BLW Lockback Knife",
    category: "Knives & Tools",
    brand: "Buck",
    description:
      'Made-in-USA lockback knife with a 3 1/8" stainless steel blade and textured thermoplastic handle. Buck Bantam 285 BLW model. Price per unit drops at 96 and 288 units. Priced at 24 units.',
    priceTiers: tiers([
      [24, 43],
      [96, 41.5],
      [288, 40],
    ]),
    image: "/images/merch/buck-bantam-285-blw-lockback-knife.webp",
    imageAlt: "Buck Bantam 285 BLW Lockback Knife",
    colors: ["Black"],
  },
  {
    id: "leatherman-rev-multi-tool",
    name: "Leatherman® Rev",
    category: "Knives & Tools",
    brand: "Leatherman",
    description:
      'Made-in-USA stainless steel multi-tool, 4" closed, with pliers, screwdrivers, wire cutters, and more. Leatherman Rev model. Price per unit drops at 48 and 144 units. Priced at 24 units.',
    priceTiers: tiers([
      [24, 66.5],
      [48, 65.5],
      [144, 62.95],
    ]),
    image: "/images/merch/leatherman-rev-multi-tool.webp",
    imageAlt: "Leatherman Rev Multi-Tool",
    colors: ["Silver"],
  },
  {
    id: "cedar-creek-valor-pocket-knife",
    name: "Cedar Creek® Valor Pocket Knife",
    category: "Knives & Tools",
    brand: "Cedar Creek",
    description:
      "Textured-handle pocket knife from Cedar Creek, in the Valor style. Offered in 2 colors. Price per unit drops at 144 and 288 units. Priced at 48 units.",
    priceTiers: tiers([
      [48, 11.75],
      [144, 11.25],
      [288, 10.5],
    ]),
    image: "/images/merch/cedar-creek-valor-pocket-knife.webp",
    imageAlt: "Cedar Creek Valor Pocket Knife",
    colors: ["Black", "Green"],
  },
  {
    id: "astor-bamboo-cheese-board-knife-set",
    name: "Astor Bamboo Cheese Board Knife Set",
    category: "Gifts & Entertaining",
    brand: "Essentials",
    description:
      "Bamboo cheese board with a cheese knife, cheese fork, and chisel knife. Astor knife set. Price per unit drops at 50, 100, 250 and 500 units. Priced at 25 units.",
    priceTiers: tiers([
      [25, 22.5],
      [50, 21.5],
      [100, 20.5],
      [250, 20],
      [500, 19.5],
    ]),
    image: "/images/merch/astor-bamboo-cheese-board-knife-set.webp",
    imageAlt: "Astor Bamboo Cheese Board Knife Set",
    colors: ["Bamboo"],
  },
  {
    id: "pu-leather-magnetic-phone-wallet",
    name: "PU Leather Magnetic Phone Card Wallet",
    category: "Tech Accessories",
    brand: "Essentials",
    description:
      "Magnetic PU leather card wallet that attaches to the back of a phone. Offered in 7 colors. Price per unit drops at 250, 500, 1000 and 2500 units. Priced at 100 units.",
    priceTiers: tiers([
      [100, 2.9],
      [250, 2.4],
      [500, 2.3],
      [1000, 2.2],
      [2500, 2.1],
    ]),
    image: "/images/merch/pu-leather-magnetic-phone-wallet.webp",
    imageAlt: "PU Leather Magnetic Phone Card Wallet",
    colors: ["Black", "Red", "Yellow", "Green", "Purple", "Brown", "Navy Blue"],
  },
  {
    id: "u-go-travel-toiletry-kit",
    name: "U-Go Travel Kit",
    category: "Gifts & Entertaining",
    brand: "Essentials",
    description:
      "Travel toiletry kit with a nylon pouch, bandages, tissue pack, toothbrush, toothpaste, deodorant soap, and shampoo. Offered in 4 colors. Price per unit drops at 250, 500 and 1000 units. Priced at 50 units.",
    priceTiers: tiers([
      [50, 10.5],
      [250, 10.1],
      [500, 9.7],
      [1000, 9.35],
    ]),
    image: "/images/merch/u-go-travel-toiletry-kit.webp",
    imageAlt: "U-Go Travel Kit",
    colors: ["Blue", "Red", "White", "Black"],
  },
  {
    id: "rpet-roll-up-picnic-blanket",
    name: "rPET Roll-Up Picnic Blanket",
    category: "Gifts & Entertaining",
    brand: "Essentials",
    description:
      "Recycled-material roll-up picnic blanket. Price per unit drops at 50, 100, 250 and 500 units. Priced at 25 units.",
    priceTiers: tiers([
      [25, 13.05],
      [50, 12.67],
      [100, 12.3],
      [250, 11.94],
      [500, 11.59],
    ]),
    image: "/images/merch/rpet-roll-up-picnic-blanket.webp",
    imageAlt: "rPET Roll-Up Picnic Blanket",
    colors: [
      "Orange Multi",
      "Red Flap/Blkred Blanket",
      "Nav Flap/Grnnav Blanket",
      "Blk Flap/Blkgra Blanket",
      "Nav Flap/Navwht Blanket",
      "Lime/Lt Blue",
      "Red/Black",
      "Royal Blue/Black",
    ],
  },
  {
    id: "rain-gauge",
    name: "Rain Gauge",
    category: "Gifts & Entertaining",
    brand: "Essentials",
    description:
      'Plastic rain gauge with a heavy-gauge 4" tub. Offered in 5 colors. Price per unit drops at 250, 500, 1000, 1500 and 2500 units. Priced at 150 units.',
    priceTiers: tiers([
      [150, 4.39],
      [250, 4.22],
      [500, 4.12],
      [1000, 4.03],
      [1500, 3.85],
      [2500, 3.77],
    ]),
    image: "/images/merch/rain-gauge.webp",
    imageAlt: "Rain Gauge",
    colors: ["White", "Blue", "Red", "Black", "Green"],
  },
  {
    id: "8pc-bbq-grill-tool-set",
    name: "8 Pc BBQ Grill Tool Set",
    category: "Gifts & Entertaining",
    brand: "Essentials",
    description:
      'Eight-piece BBQ set with spatula, fork, tongs, basting brush, and four skewers in a zip polyester case with 12" handles. Offered in Black. Price per unit drops at 75, 150 and 300 units. Priced at 25 units.',
    priceTiers: tiers([
      [25, 21.59],
      [75, 20.59],
      [150, 19.59],
      [300, 18.59],
    ]),
    image: "/images/merch/8pc-bbq-grill-tool-set.webp",
    imageAlt: "8 Pc BBQ Grill Tool Set",
    colors: ["Black"],
  },
  {
    id: "pickleball-paddle",
    name: "Pickleball Paddle",
    category: "Outdoor & Sports",
    brand: "Essentials",
    description:
      "Single pickleball paddle in White-Black. Price per unit drops at 300, 600, 1200 and 1800 units. Priced at 100 units.",
    priceTiers: tiers([
      [100, 6.1],
      [300, 5.94],
      [600, 5.82],
      [1200, 5.57],
      [1800, 5.3],
    ]),
    image: "/images/merch/pickleball-paddle.webp",
    imageAlt: "Pickleball Paddle",
    colors: ["White-Black"],
  },
  {
    id: "carbon-fiber-pickleball-set",
    name: "Carbon Fiber Pickleball Racket Paddle Set",
    category: "Outdoor & Sports",
    brand: "Essentials",
    description:
      "Carbon fiber pickleball set with 2 rackets, 4 balls, and a carrying bag, in a lightweight, fast-swing design. Offered in 2 colors. Price per unit drops at 100, 300, 1000, 5000 and 10000 units. Priced at 50 units.",
    priceTiers: tiers([
      [50, 35.683],
      [100, 35.517],
      [300, 35.35],
      [1000, 35.183],
      [5000, 35.017],
      [10000, 34.85],
    ]),
    image: "/images/merch/carbon-fiber-pickleball-set.webp",
    imageAlt: "Carbon Fiber Pickleball Racket Paddle Set",
    colors: ["Black", "Gray"],
  },
  {
    id: "cross-classic-century-pen",
    name: "Cross® Classic Century Ballpoint Pen",
    category: "Office & Writing",
    brand: "Cross",
    description:
      "Chrome ballpoint pen from Cross, in the Classic Century style. Offered in Chrome only. Priced at 12 units.",
    priceTiers: tiers([[12, 34.99]]),
    image: "/images/merch/cross-classic-century-pen.webp",
    imageAlt: "Cross Classic Century Ballpoint Pen",
    colors: ["Chrome"],
  },
  {
    id: "bic-clic-stic-pen",
    name: "BIC® Clic Stic® Pen",
    category: "Office & Writing",
    brand: "BIC",
    description:
      "Retractable ballpoint pen from BIC, in the Clic Stic style. Offered in 12 colors. Priced at 250 units.",
    priceTiers: tiers([[250, 0.59]]),
    image: "/images/merch/bic-clic-stic-pen.webp",
    imageAlt: "BIC Clic Stic Pen",
    colors: [
      "Black",
      "Forest Green",
      "Metallic Sand",
      "Slate",
      "Blue",
      "Green",
      "Navy",
      "Teal",
      "Burgundy",
      "Metallic Dark Blue",
      "Orange",
      "White",
    ],
  },
  {
    id: "bamboo-desk-organizer",
    name: "Bamboo Desk Organizer with Stylus Pen and Phone Holder",
    category: "Office & Writing",
    brand: "Essentials",
    description:
      "Bamboo desk organizer with a stylus pen, phone holder, 3 pen slots, and a sticky note pad. Price per unit drops at 150, 250, 500 and 1000 units. Priced at 75 units.",
    priceTiers: tiers([
      [75, 8.35],
      [150, 8.25],
      [250, 8.15],
      [500, 8.05],
      [1000, 7.95],
    ]),
    image: "/images/merch/bamboo-desk-organizer.webp",
    imageAlt: "Bamboo Desk Organizer with Stylus Pen and Phone Holder",
    colors: ["Brown"],
  },
  {
    id: "die-cut-stickers",
    name: "Die-Cut Stickers",
    category: "Event & Signage",
    brand: "Essentials",
    description:
      'Full-color custom vinyl die-cut stickers in your choice of shape, from 2" to 5". Price per unit drops at 100, 200 and 300 units. Priced at 50 units.',
    priceTiers: tiers([
      [50, 1.61],
      [100, 0.96],
      [200, 0.6],
      [300, 0.468],
    ]),
    image: "/images/merch/die-cut-stickers.webp",
    imageAlt: "Die-Cut Stickers",
    colors: ["Custom (full-color print)"],
  },
];

// Per-color photos live in colorImages.json (productId -> color -> image path)
// so they can be sourced in bulk without touching individual product entries.
type ColorImageMap = Record<string, Record<string, string>>;

// Several agents add photos in parallel, each into its own file; they are merged here.
function mergeColorImageMaps(...maps: ColorImageMap[]): ColorImageMap {
  const merged: ColorImageMap = {};
  for (const map of maps) {
    for (const [productId, byColor] of Object.entries(map)) {
      merged[productId] = { ...merged[productId], ...byColor };
    }
  }
  return merged;
}

const colorImageOverrides = mergeColorImageMaps(
  colorImageMapJson as ColorImageMap,
  colorImagesExtra1 as ColorImageMap,
  colorImagesExtra2 as ColorImageMap,
  colorImagesExtra3 as ColorImageMap,
  colorImagesExtra4 as ColorImageMap,
  colorImagesExtra5 as ColorImageMap,
  colorImagesExtra6 as ColorImageMap,
  colorImagesExtra7 as ColorImageMap,
  colorImagesExtra8 as ColorImageMap,
  colorImagesExtra9 as ColorImageMap,
  colorImagesExtra10 as ColorImageMap,
  colorImagesExtra11 as ColorImageMap,
  colorImagesExtra12 as ColorImageMap,
  colorImagesExtra13 as ColorImageMap,
  colorImagesExtra14 as ColorImageMap,
  colorImagesExtra15 as ColorImageMap,
  colorImagesExtra16 as ColorImageMap,
  colorImagesExtra17 as ColorImageMap,
  colorImagesExtra18 as ColorImageMap,
  colorImagesExtra19 as ColorImageMap,
  colorImagesExtra20 as ColorImageMap,
  colorImagesExtra21 as ColorImageMap,
  colorImagesExtra22 as ColorImageMap,
  colorImagesExtra23 as ColorImageMap,
  colorImagesExtra24 as ColorImageMap,
  colorImagesExtra25 as ColorImageMap,
  colorImagesExtra26 as ColorImageMap,
  colorImagesExtra27 as ColorImageMap,
  colorImagesExtra28 as ColorImageMap,
  colorImagesExtra29 as ColorImageMap,
  colorImagesExtra30 as ColorImageMap,
  colorImagesExtra31 as ColorImageMap,
  colorImagesExtra32 as ColorImageMap,
  colorImagesExtra33 as ColorImageMap,
  colorImagesExtra34 as ColorImageMap,
  colorImagesExtra35 as ColorImageMap,
  colorImagesExtra36 as ColorImageMap,
  colorImagesExtra37 as ColorImageMap,
  colorImagesExtra38 as ColorImageMap,
  colorImagesExtra39 as ColorImageMap,
  colorImagesExtra40 as ColorImageMap,
  colorImagesExtra41 as ColorImageMap,
  colorImagesExtra42 as ColorImageMap,
  colorImagesExtra43 as ColorImageMap,
  colorImagesExtra44 as ColorImageMap,
  colorImagesExtra45 as ColorImageMap,
  colorImagesExtra46 as ColorImageMap,
  colorImagesExtra47 as ColorImageMap,
  colorImagesExtra48 as ColorImageMap,
  colorImagesExtra49 as ColorImageMap,
  colorImagesExtra50 as ColorImageMap,
  colorImagesExtra51 as ColorImageMap,
  colorImagesExtra52 as ColorImageMap,
  colorImagesExtra53 as ColorImageMap,
  colorImagesExtra54 as ColorImageMap,
  colorImagesExtra55 as ColorImageMap,
  colorImagesExtra56 as ColorImageMap,
  colorImagesExtra57 as ColorImageMap,
  colorImagesExtra58 as ColorImageMap,
  colorImagesExtra59 as ColorImageMap,
  colorImagesExtra60 as ColorImageMap,
  colorImagesExtra61 as ColorImageMap,
  colorImagesExtra62 as ColorImageMap,
  colorImagesExtra63 as ColorImageMap,
  colorImagesExtra64 as ColorImageMap,
  colorImagesExtra65 as ColorImageMap
);

// Replacement main photos (productId -> /images/merch/alt/...), used when the supplier's
// default photo shows another company's logo or is otherwise unsuitable.
const imageOverrides = imageOverridesJson as Record<string, string>;

// Products whose main photo already shows every color (a pen lineup): no per-color photos needed.
const colorsShownInPhotoIds = new Set(colorsShownInPhotoJson as string[]);

function withColorImages(product: MerchProduct): MerchProduct {
  const extra = colorImageOverrides[product.id];
  const image = imageOverrides[product.id] ?? product.image;
  const withImage = image === product.image ? product : { ...product, image };
  const withColors = extra
    ? { ...withImage, colorImages: { ...withImage.colorImages, ...extra } }
    : withImage;
  return colorsShownInPhotoIds.has(product.id)
    ? { ...withColors, allColorsInPhoto: true }
    : withColors;
}

const productFees = productFeesJson as unknown as Record<
  string,
  Partial<PublicFees> & { qur?: boolean; catalog?: [quantity: number, price: number][] }
>;
const feeOverrides = feeOverridesJson as Record<string, Partial<PublicFees>>;

/**
 * Turns a product's catalog tiers into the all-in prices a customer sees, once, at load.
 * Fees come from the collected supplier data (productFees.json, built by
 * scripts/buildProductFees.mjs); anything missing is filled from the high-side estimates in
 * allInPricing.ts and flagged `estimated`. A product whose required price or charge is
 * quote-on-request gets `requestQuote` and no price is shown or charged for it.
 */
/**
 * True when ESP+'s catalog prices for the listed variant agree with the site's own tiers closely
 * enough to be the same product and variant (a mix-up would show as a large gap), so they can
 * replace the site's stored tiers.
 */
function espCatalogPlausible(
  site: MerchPriceTier[],
  esp: [quantity: number, price: number][]
): boolean {
  if (esp.length === 0) return false;
  const siteByQty = new Map(site.map((tier) => [tier.quantity, tier.price]));
  let compared = 0;
  for (const [quantity, price] of esp) {
    const mine = siteByQty.get(quantity);
    if (mine === undefined) continue;
    compared += 1;
    const ratio = price / mine;
    if (ratio < 0.6 || ratio > 1.6) return false;
  }
  if (compared > 0) return true;
  const minSite = Math.min(...site.map((tier) => tier.price));
  const minEsp = Math.min(...esp.map(([, price]) => price));
  const ratio = minEsp / minSite;
  return ratio >= 0.6 && ratio <= 1.6;
}

/**
 * Products whose stored site price disagreed with ESP+ by more than espCatalogPlausible allows,
 * reviewed on 2026-11-12: the site price was wrong (a copied grid, a stale price or another
 * size), and ESP+ is the stated base price, so ESP+ is used. The 30 oz Intrepid tumbler was
 * confirmed by hand on ESP+ (#551036, $17.43 at 36, against a site price of $73.35). The mini
 * umbrella is deliberately not listed: its first ESP+ grid is the 7-day rush version.
 */
const ESP_PRICE_CONFIRMED = new Set<string>([
  "30-oz-full-color-intrepid-recycled-stainless-steel-tumbler-38806",
  "brand-diplomat-custom-branded-logo-rug-4-ft-91626",
  "2-5-inch-round-pu-foam-stress-ball-90211",
  "magnet-4-x-6-square-corners-74699",
  "luxsling-soft-pu-premium-shoulder-backpack-54567",
  "samsonite-better-than-basic-laptop-backpack-29605",
  "a7-pu-leather-notebook-with-pen-loop-and-elastic-closure-21512",
  "custom-mylar-balloon-01859",
]);

function withAllInPricing(product: MerchProduct): MerchProduct {
  const known = productFees[product.id];
  // Use ESP+'s own catalog prices when collected (they are the prices quotes are built from).
  const catalogTiers: MerchPriceTier[] =
    known?.catalog &&
    (ESP_PRICE_CONFIRMED.has(product.id) || espCatalogPlausible(product.priceTiers, known.catalog))
      ? known.catalog.map(([quantity, price]) => ({ quantity, price }))
      : product.priceTiers;
  const base = estimatedFees(product.category, catalogTiers[0]?.price);
  const fees: PublicFees = {
    ...base,
    ...(known?.setup !== undefined ? { setup: known.setup } : {}),
    ...(known?.run !== undefined ? { run: known.run } : {}),
    ...(known?.perCarton && known?.billableLb
      ? { perCarton: known.perCarton, billableLb: known.billableLb, unitLb: undefined }
      : {}),
    estimated: known ? known.estimated !== false : true,
    ...feeOverrides[product.id],
  };
  if (fees.perCarton && fees.billableLb) delete fees.unitLb;
  const pricing: ProductPricing = { catalog: catalogTiers, fees };
  return {
    ...product,
    pricing,
    priceTiers: allInTiers(pricing),
    ...(known?.qur ? { requestQuote: true } : {}),
  };
}

/**
 * Bulk-imported catalog (scripts/importCatalog.mjs). importedProducts.json
 * holds raw ESP "Catalog Price" tiers only, with no markup, through tiers() — the same path every curated product uses. The file
 * never carries ESP ids, suppliers or product numbers (it ships to browsers).
 */
export interface ImportedProductRecord {
  id: string;
  name: string;
  category: string;
  brand: string;
  description: string;
  /** [quantity, ESP catalog price] pairs, ascending by quantity. */
  tiers: [quantity: number, espPrice: number][];
  image: string;
  imageAlt: string;
  /** Omitted when the product has no real color options (no swatches, no color step). */
  colors?: string[];
  /** Set for size-priced products: the product page shows it under the price. */
  priceNote?: string;
}

export function isImportedProductRecord(value: unknown): value is ImportedProductRecord {
  if (typeof value !== "object" || value === null) return false;
  const r = value as Record<string, unknown>;
  return (
    typeof r.id === "string" &&
    typeof r.name === "string" &&
    typeof r.category === "string" &&
    typeof r.brand === "string" &&
    typeof r.description === "string" &&
    typeof r.image === "string" &&
    typeof r.imageAlt === "string" &&
    (r.priceNote === undefined || typeof r.priceNote === "string") &&
    (r.colors === undefined ||
      (Array.isArray(r.colors) && r.colors.every((c) => typeof c === "string"))) &&
    Array.isArray(r.tiers) &&
    r.tiers.length > 0 &&
    r.tiers.every(
      (t) =>
        Array.isArray(t) && t.length === 2 && typeof t[0] === "number" && typeof t[1] === "number"
    )
  );
}

export function toImportedProduct(record: ImportedProductRecord): MerchProduct {
  return {
    id: record.id,
    name: record.name,
    category: record.category,
    brand: record.brand,
    description: record.description,
    priceTiers: tiers(record.tiers),
    image: record.image,
    imageAlt: record.imageAlt,
    colors: record.colors && record.colors.length > 0 ? record.colors : undefined,
    ...((record.priceNote ?? (priceNoteOverridesJson as Record<string, string>)[record.id])
      ? {
          priceNote:
            record.priceNote ?? (priceNoteOverridesJson as Record<string, string>)[record.id],
        }
      : {}),
  };
}

const importedProducts: MerchProduct[] = (importedProductsJson as unknown[])
  .filter(isImportedProductRecord)
  .map(toImportedProduct);

/**
 * The price table already shows every minimum, so a trailing "Priced at N units." sentence is
 * never displayed (curated copy still carries it in source; imported copy no longer does).
 */
function withoutPricedAtTail(product: MerchProduct): MerchProduct {
  const description = product.description.replace(/\s*Priced at [\d,]+ units?\.?\s*$/i, "").trim();
  return description === product.description ? product : { ...product, description };
}

// Products taken off the storefront (e.g. photos that show another company's logo or a
// real person) without deleting their data. id -> reason; remove an entry to restore it.
const hiddenProductIds = new Set(Object.keys(hiddenProductsJson as Record<string, string>));

/** Every product in the data files, hidden ones included. For data-integrity checks, not the storefront. */
export const allProducts: MerchProduct[] = [...curatedProducts, ...importedProducts]
  .map(withoutPricedAtTail)
  .map(withColorImages)
  .map(withAllInPricing);

// Imported products go live only after their main photo has been checked for other
// companies' logos, sample imprints and faces. New imports stay off the storefront until
// their id is added to photoReviewed.json (curated products are always reviewed).
const photoReviewedIds = new Set(photoReviewedJson as string[]);
const curatedIds = new Set(curatedProducts.map((product) => product.id));

/** Imported products whose photos have not been reviewed yet (kept off the storefront). */
export const unreviewedProducts: MerchProduct[] = allProducts.filter(
  (product) => !curatedIds.has(product.id) && !photoReviewedIds.has(product.id)
);

export const products: MerchProduct[] = allProducts.filter(
  (product) =>
    !hiddenProductIds.has(product.id) &&
    (curatedIds.has(product.id) || photoReviewedIds.has(product.id))
);

import imprintAreasJson from "./imprintAreas.json";

// Logo placement for the "see your logo on it" preview. Values are % of the
// rendered product photo: top/left are the logo's center point, width is the
// logo's width as % of the photo width.
//
// Resolution order (see resolveImprintArea): a product's own `imprintArea`,
// then its entry in imprintAreas.json, then CATEGORY_IMPRINT_DEFAULTS, then
// FALLBACK_IMPRINT. Layers merge field by field, so a JSON entry can be just
// { "width": 30 } or { "hide": true } and inherit the rest.
//
// The category defaults are for photos nobody has tuned yet, so they favour
// the most common shot in each category (e.g. left-chest on a polo model).
// Anything that deviates, such as centered tee prints, flat-lay garments,
// cylindrical drinkware photographed as a collage, belongs in the JSON file.
export const CATEGORY_IMPRINT_DEFAULTS: Record<string, ImprintArea> = {
  // Left chest: the wearer's left sits on the viewer's right of the garment.
  Apparel: { top: 38, left: 59, width: 9 },
  // Center of the barrel, a little above the midpoint.
  Drinkware: { top: 52, left: 50, width: 22 },
  Bags: { top: 48, left: 50, width: 24 },
  "Tech Accessories": { top: 50, left: 50, width: 20 },
  "Office & Writing": { top: 48, left: 50, width: 20 },
  "Event & Signage": { top: 50, left: 50, width: 22 },
  // Caps/visors/beanies: front panel, above center and fairly small.
  Headwear: { top: 38, left: 45, width: 16 },
  // Mixed bag (balls, towels, umbrellas, coolers...): centered, mid-size.
  "Outdoor & Sports": { top: 50, left: 50, width: 20 },
  // Bottles, kits, sanitizer, etc.: lower-center like drinkware, slightly smaller.
  "Health & Wellness": { top: 48, left: 50, width: 22 },
  // Rugs and floor mats: the logo is printed large across the center.
  "Home & Decor": { top: 50, left: 50, width: 40 },
  // Packaged food, car items, seasonal gifts, toys: centered, mid-size.
  "Food & Treats": { top: 50, left: 50, width: 24 },
  Automotive: { top: 50, left: 50, width: 26 },
  "Seasonal & Holiday": { top: 50, left: 50, width: 24 },
  "Kids & Toys": { top: 50, left: 50, width: 22 },
  "Awards & Recognition": { top: 50, left: 50, width: 30 },
  // Printed pieces (door hangers, postcards, folders, magnets): logo centered and large.
  "Print & Collateral": { top: 50, left: 50, width: 40 },
  // Stress balls, fans, wristbands, buttons: small items, logo centered and mid-size.
  "Promo Giveaways": { top: 50, left: 50, width: 24 },
  // Lanyards, badge holders and name badges: logo centered along the strap or badge face.
  "Lanyards & Badges": { top: 50, left: 50, width: 20 },
  // Boards, blankets, kits: centered, mid-size.
  "Gifts & Entertaining": { top: 50, left: 50, width: 22 },
  // Blades and handles are small and photographed at angles; keep it modest.
  "Knives & Tools": { top: 50, left: 40, width: 12 },
};

const FALLBACK_IMPRINT: ImprintArea = { top: 50, left: 50, width: 22 };

/** Per-product overrides keyed by product id; any subset of ImprintArea. */
export type ImprintOverrides = Record<string, Partial<ImprintArea>>;

const IMPRINT_OVERRIDES = imprintAreasJson as unknown as ImprintOverrides;

/**
 * Pure lookup so the layering can be tested without the whole catalog.
 * Product's own imprintArea wins over the JSON entry, which wins over the
 * category default, which wins over the fallback.
 */
export function resolveImprintArea(
  product: Pick<MerchProduct, "id" | "category" | "imprintArea">,
  overrides: ImprintOverrides = IMPRINT_OVERRIDES
): ImprintArea {
  return {
    ...(CATEGORY_IMPRINT_DEFAULTS[product.category] ?? FALLBACK_IMPRINT),
    ...overrides[product.id],
    ...product.imprintArea,
  };
}

export function getImprintArea(product: MerchProduct): ImprintArea {
  return resolveImprintArea(product);
}

export function getProductById(id: string): MerchProduct | undefined {
  return products.find((product) => product.id === id);
}

/** Best (lowest per-unit) price the given quantity qualifies for. */
export function tierForQuantity(product: MerchProduct, quantity: number): MerchPriceTier {
  const sorted = [...product.priceTiers].sort((a, b) => a.quantity - b.quantity);
  let best = sorted[0];
  for (const tier of sorted) {
    if (quantity >= tier.quantity) best = tier;
  }
  return best;
}

/** Lowest-quantity tier's price — used as each product's headline "starting" price. */
export function startingPrice(product: MerchProduct): number {
  return [...product.priceTiers].sort((a, b) => a.quantity - b.quantity)[0].price;
}

/**
 * Groups products by brand and orders brands by their priciest item,
 * highest first — a simple anchoring effect so premium/name-brand items
 * (Peter Millar, Holderness & Bourne, Samsonite...) are seen before
 * "Essentials" private-label items, setting a quality impression up front.
 * "Essentials" is always pushed last regardless of its price spread.
 */
export function groupByBrand(list: MerchProduct[]): { brand: string; items: MerchProduct[] }[] {
  const byBrand = new Map<string, MerchProduct[]>();
  for (const product of list) {
    const group = byBrand.get(product.brand);
    if (group) group.push(product);
    else byBrand.set(product.brand, [product]);
  }

  const groups = Array.from(byBrand.entries()).map(([brand, items]) => ({
    brand,
    items: [...items].sort((a, b) => startingPrice(b) - startingPrice(a)),
  }));

  groups.sort((a, b) => {
    if (a.brand === "Essentials") return 1;
    if (b.brand === "Essentials") return -1;
    return startingPrice(b.items[0]) - startingPrice(a.items[0]);
  });

  return groups;
}

/** True when at least one color of the product has its own real photo. */
function hasColorPhotos(product: MerchProduct): boolean {
  return Object.keys(product.colorImages ?? {}).length > 0;
}

/**
 * Groups products by category (in the fixed merchandiseCategories order: how
 * shoppers actually browse, "I need drinkware," not "I want Peter Millar")
 * and merchandises each category like a catalog:
 *   1. product type, in the taxonomy's display order (see productTypes.ts);
 *   2. inside a type, one block per brand: the brand with the most products
 *      in the type first (ties A to Z), unbranded "Essentials" always the
 *      last block, so name brands are never interleaved with it;
 *   3. inside a block: products with per-color photos first, then the lowest
 *      starting customer price, then name A to Z.
 * `types` summarises the category in that order (counts and brand blocks).
 */
export function groupByCategory(
  list: MerchProduct[]
): { category: string; items: MerchProduct[]; types: TypeSummary[] }[] {
  const byCategory = new Map<string, MerchProduct[]>();
  for (const product of list) {
    const group = byCategory.get(product.category);
    if (group) group.push(product);
    else byCategory.set(product.category, [product]);
  }

  return merchandiseCategories
    .filter((category) => byCategory.has(category))
    .map((category) => {
      const entries = byCategory.get(category)!.map((product) => ({
        product,
        type: productTypeOf(product),
        brand: product.brand,
        hasColorPhotos: hasColorPhotos(product),
        price: startingPrice(product),
        name: product.name,
      }));
      const items = orderByTypeAndBrand(entries, category).map((entry) => entry.product);
      return {
        category,
        items,
        types: summarizeTypes(
          items.map((product) => ({ type: productTypeOf(product), brand: product.brand })),
          category
        ),
      };
    });
}
