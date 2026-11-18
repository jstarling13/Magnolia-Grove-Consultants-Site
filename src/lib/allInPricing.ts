/**
 * All-in pricing: the one number a customer sees. Pure and framework-free
 * (it ships in the client bundle), so the product page, cart and checkout API
 * can never disagree.
 *
 *   total   = catalog price x qty + setup (once per order) + run charges x qty + ground shipping
 *   perUnit = total / qty, rounded to the cent
 *
 * Only sales tax is left out. The catalog price is the supplier's published
 * quantity-break price with no markup added.
 *
 * Shipping model (same as the written quotes): for each carton $18.00 plus
 * $0.85 per billable lb, where billable weight is the greater of actual weight
 * or L x W x H / 139 per carton, with a $15 minimum per shipment and
 * cartons = ceil(qty / units per carton).
 *
 * When a supplier gives no carton data the fees are ESTIMATED from a
 * per-unit weight, always on the high side: a quote that comes in a little
 * high is better than one that later needs more money. Estimated fees are
 * flagged `estimated`.
 */

export const SHIPPING_BASE_PER_CARTON = 18;
export const SHIPPING_PER_BILLABLE_LB = 0.85;
export const SHIPPING_MINIMUM = 15;
export const DIM_WEIGHT_DIVISOR = 139;
/** Heaviest carton the estimator assumes (used only when the supplier gave no carton data). */
export const ESTIMATED_CARTON_LB = 40;

/** Shown under every price breakdown: setup is charged once per item ordered, never per unit. */
export const SETUP_ONCE_NOTE = "Setup is a one-time charge for this item, not per unit.";

export const PRICE_INCLUDES_NOTE =
  "Price includes setup and shipping. Sales tax, if any, added at checkout.";

export interface PricingTier {
  quantity: number;
  /** Supplier catalog price per unit at this quantity (no markup). */
  price: number;
}

export interface PublicFees {
  /** One-time setup charge per order, in dollars. */
  setup: number;
  /** Required decoration run charge per unit, in dollars. */
  run: number;
  /** Units in one supplier carton (real carton data). */
  perCarton?: number;
  /** Billable lb of one full carton (real carton data). */
  billableLb?: number;
  /** Estimated pounds per unit, used when there is no carton data. */
  unitLb?: number;
  /** True when any fee value is an estimate rather than supplier data. */
  estimated: boolean;
}

/** What a client needs to price any quantity of one product. */
export interface ProductPricing {
  /** Catalog price tiers, ascending by quantity. */
  catalog: PricingTier[];
  fees: PublicFees;
}

export interface AllInQuote {
  quantity: number;
  catalogUnit: number;
  merchandise: number;
  setup: number;
  run: number;
  shipping: number;
  cartons: number;
  total: number;
  perUnit: number;
  estimated: boolean;
}

export function roundCents(value: number): number {
  return Math.round(value * 100 + Number.EPSILON) / 100;
}

/** Billable lb of one carton: the greater of actual weight and dimensional weight. */
export function billableLbPerCarton(
  actualLb: number,
  lengthIn: number,
  widthIn: number,
  heightIn: number
): number {
  const dim = (lengthIn * widthIn * heightIn) / DIM_WEIGHT_DIVISOR;
  return Math.max(actualLb, dim);
}

/** The catalog tier a quantity buys: the highest tier it reaches (the first tier below the minimum). */
export function catalogTierFor(catalog: readonly PricingTier[], quantity: number): PricingTier {
  let best = catalog[0];
  for (const tier of catalog) if (quantity >= tier.quantity) best = tier;
  return best;
}

export function shippingFor(
  fees: Pick<PublicFees, "perCarton" | "billableLb" | "unitLb">,
  quantity: number
): { shipping: number; cartons: number } {
  let cartons: number;
  let billable: number;
  if (fees.perCarton && fees.perCarton > 0 && fees.billableLb && fees.billableLb > 0) {
    cartons = Math.ceil(quantity / fees.perCarton);
    billable = cartons * fees.billableLb;
  } else {
    // Estimated: spread the order's weight over cartons of at most ESTIMATED_CARTON_LB.
    const lb = Math.max(fees.unitLb ?? 1, 0.01) * quantity;
    cartons = Math.max(1, Math.ceil(lb / ESTIMATED_CARTON_LB));
    billable = lb;
  }
  const raw = cartons * SHIPPING_BASE_PER_CARTON + billable * SHIPPING_PER_BILLABLE_LB;
  return { shipping: roundCents(Math.max(SHIPPING_MINIMUM, raw)), cartons };
}

/** The all-in quote for `quantity` units. */
export function quoteAllIn(pricing: ProductPricing, quantity: number): AllInQuote {
  const qty = Math.max(1, Math.floor(quantity));
  const tier = catalogTierFor(pricing.catalog, qty);
  const merchandise = roundCents(tier.price * qty);
  const setup = roundCents(pricing.fees.setup);
  const run = roundCents(pricing.fees.run * qty);
  const { shipping, cartons } = shippingFor(pricing.fees, qty);
  const total = roundCents(merchandise + setup + run + shipping);
  return {
    quantity: qty,
    catalogUnit: tier.price,
    merchandise,
    setup,
    run,
    shipping,
    cartons,
    total,
    perUnit: roundCents(total / qty),
    estimated: pricing.fees.estimated,
  };
}

/** The per-unit all-in price at each catalog quantity break. */
export function allInTiers(pricing: ProductPricing): PricingTier[] {
  return pricing.catalog.map((tier) => ({
    quantity: tier.quantity,
    price: quoteAllIn(pricing, tier.quantity).perUnit,
  }));
}

const usd = (value: number) =>
  `$${value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

/**
 * The breakdown under the price table, e.g.
 * "25 plaques x $6.80 = $170.00 · Setup $75.00 · Shipping $22.40 · Total $267.40 ($10.70 each)".
 */
export function breakdownLine(quote: AllInQuote, noun = "units"): string {
  const parts = [
    `${quote.quantity.toLocaleString("en-US")} ${noun} x ${usd(quote.catalogUnit)} = ${usd(quote.merchandise)}`,
  ];
  if (quote.setup > 0) parts.push(`Setup ${usd(quote.setup)}`);
  if (quote.run > 0) parts.push(`Decoration ${usd(quote.run)}`);
  parts.push(`Shipping ${usd(quote.shipping)}`);
  parts.push(`Total ${usd(quote.total)} (${usd(quote.perUnit)} each)`);
  return parts.join(" · ");
}

/**
 * Splits one product's total across its color lines in whole cents so the
 * lines always add up to the product total exactly.
 */
export function allocateCents(total: number, quantities: readonly number[]): number[] {
  const totalQty = quantities.reduce((sum, q) => sum + q, 0);
  if (totalQty <= 0) return quantities.map(() => 0);
  const totalCents = Math.round(total * 100);
  const shares = quantities.map((q) => Math.floor((totalCents * q) / totalQty));
  let left = totalCents - shares.reduce((sum, c) => sum + c, 0);
  for (let i = 0; left > 0 && i < shares.length; i++, left--) shares[i] += 1;
  return shares.map((c) => c / 100);
}

// ---------------------------------------------------------------------------
// Estimates for products whose supplier gave no usable carton or setup data.
// Deliberately high.
// ---------------------------------------------------------------------------

/** One-time setup assumed when the supplier lists none (it may well be free; unknown is not free). */
export const ESTIMATED_SETUP = 75;

/**
 * Pounds per unit, rounded up generously, by storefront category. The first ten categories are set
 * near the 85th to 90th percentile of the per-unit carton weights collected from ESP+ (so most
 * products come in under the estimate); the rest are first guesses until their data is collected.
 */
export const ESTIMATED_UNIT_LB: Record<string, number> = {
  Apparel: 2,
  Headwear: 0.9,
  Drinkware: 2,
  Bags: 3,
  "Tech Accessories": 1.3,
  "Office & Writing": 1.5,
  "Event & Signage": 20,
  "Knives & Tools": 1,
  "Gifts & Entertaining": 3.5,
  "Outdoor & Sports": 8,
  "Health & Wellness": 0.8,
  "Home & Decor": 9,
  "Food & Treats": 4,
  Automotive: 2.5,
  "Seasonal & Holiday": 1.5,
  "Kids & Toys": 1,
  "Awards & Recognition": 6,
  "Print & Collateral": 0.6,
  "Promo Giveaways": 0.5,
  "Lanyards & Badges": 0.2,
};
export const ESTIMATED_UNIT_LB_FALLBACK = 2;

/**
 * Per-unit weight as a share of the lowest-tier catalog price. In the collected carton data
 * (1,710 products) billable weight per unit is at most about 0.21 lb per catalog dollar for 95%
 * of products, so 0.25 stays on the high side while keeping a $0.10 item from being priced as
 * if it weighed as much as the typical item in its category.
 */
export const ESTIMATED_LB_PER_PRICE_DOLLAR = 0.25;
export const ESTIMATED_UNIT_LB_FLOOR = 0.05;

/** Fees for a product with no supplier carton data: high-side estimates. */
export function estimatedFees(category: string, unitPrice?: number): PublicFees {
  const categoryLb = ESTIMATED_UNIT_LB[category] ?? ESTIMATED_UNIT_LB_FALLBACK;
  const priceLb =
    unitPrice !== undefined && unitPrice > 0
      ? Math.max(unitPrice * ESTIMATED_LB_PER_PRICE_DOLLAR, ESTIMATED_UNIT_LB_FLOOR)
      : categoryLb;
  return {
    setup: ESTIMATED_SETUP,
    run: 0,
    unitLb: Math.round(Math.min(categoryLb, priceLb) * 100) / 100,
    estimated: true,
  };
}
