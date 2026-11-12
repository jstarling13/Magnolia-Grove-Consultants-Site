import { describe, expect, it } from "vitest";
import {
  allInTiers,
  allocateCents,
  billableLbPerCarton,
  breakdownLine,
  estimatedFees,
  quoteAllIn,
  shippingFor,
  type ProductPricing,
} from "@/lib/allInPricing";

// Order MG-00010: Clear Desk Plaque, 25 units. $6.80 each = $170.00, $75 setup, $22.40 ground shipping.
const plaque: ProductPricing = {
  catalog: [
    { quantity: 25, price: 6.8 },
    { quantity: 50, price: 5.317 },
    { quantity: 100, price: 4.867 },
    { quantity: 250, price: 4.467 },
    { quantity: 500, price: 4.3 },
  ],
  fees: { setup: 75, run: 0, perCarton: 25, billableLb: 5.18, estimated: true },
};

describe("quoteAllIn", () => {
  it("prices the MG-00010 plaque at $267.40 for 25 units ($10.70 each)", () => {
    const q = quoteAllIn(plaque, 25);
    expect(q.merchandise).toBe(170);
    expect(q.setup).toBe(75);
    expect(q.shipping).toBe(22.4);
    expect(q.total).toBe(267.4);
    expect(q.perUnit).toBe(10.7);
  });

  it("uses the catalog price with no markup at every break", () => {
    expect(quoteAllIn(plaque, 25).catalogUnit).toBe(6.8);
    expect(quoteAllIn(plaque, 50).catalogUnit).toBe(5.317);
    expect(quoteAllIn(plaque, 500).catalogUnit).toBe(4.3);
  });

  it("charges setup once per order, not per unit", () => {
    expect(quoteAllIn(plaque, 500).setup).toBe(75);
  });

  it("adds a required run charge per unit", () => {
    const q = quoteAllIn({ ...plaque, fees: { ...plaque.fees, run: 0.25 } }, 100);
    expect(q.run).toBe(25);
    expect(q.total).toBe(Math.round((q.merchandise + q.setup + q.run + q.shipping) * 100) / 100);
  });

  it("builds the per-unit table from the same quotes", () => {
    const tiers = allInTiers(plaque);
    expect(tiers[0]).toEqual({ quantity: 25, price: 10.7 });
    expect(tiers.map((t) => t.quantity)).toEqual([25, 50, 100, 250, 500]);
  });
});

describe("shipping", () => {
  it("is $18 per carton plus $0.85 per billable lb, minimum $15", () => {
    expect(shippingFor({ perCarton: 100, billableLb: 20 }, 100).shipping).toBe(35);
    expect(shippingFor({ perCarton: 100, billableLb: 20 }, 101).shipping).toBe(70);
    expect(shippingFor({ perCarton: 1000, billableLb: 0.5 }, 1).shipping).toBe(18.43);
  });

  it("never goes below the $15 minimum", () => {
    expect(shippingFor({ unitLb: 0.01 }, 1).shipping).toBeGreaterThanOrEqual(15);
  });

  it("bills the greater of actual and dimensional weight (L x W x H / 139)", () => {
    expect(billableLbPerCarton(10, 20, 20, 20)).toBeCloseTo(57.55, 1);
    expect(billableLbPerCarton(60, 10, 10, 10)).toBe(60);
  });

  it("estimates high from a per-unit weight when there is no carton data", () => {
    const q = quoteAllIn(
      { catalog: [{ quantity: 25, price: 10 }], fees: estimatedFees("Apparel") },
      25
    );
    expect(q.estimated).toBe(true);
    expect(q.setup).toBe(75);
    // 25 units x 2 lb = 50 lb: two cartons of at most 40 lb, 2 x $18 + 50 x $0.85
    expect(q.shipping).toBe(78.5);
  });
});

describe("allocateCents and breakdownLine", () => {
  it("splits a total across color lines so the lines add up exactly", () => {
    const shares = allocateCents(267.4, [10, 10, 5]);
    expect(Math.round(shares.reduce((a, b) => a + b, 0) * 100)).toBe(26740);
  });

  it("writes the breakdown shown under the price table", () => {
    expect(breakdownLine(quoteAllIn(plaque, 25), "plaques")).toBe(
      "25 plaques x $6.80 = $170.00 · Setup $75.00 · Shipping $22.40 · Total $267.40 ($10.70 each)"
    );
  });
});

describe("estimated weight bounded by the product's own price", () => {
  it("keeps a cheap item in a heavy category from being estimated at the category weight", () => {
    const cheap = estimatedFees("Health & Wellness", 0.1);
    expect(cheap.unitLb).toBe(0.05);
    expect(estimatedFees("Health & Wellness").unitLb).toBe(0.8);
  });

  it("never exceeds the category weight, and scales with price below it", () => {
    expect(estimatedFees("Apparel", 400).unitLb).toBe(2);
    expect(estimatedFees("Apparel", 4).unitLb).toBe(1);
  });
});
