import { describe, expect, it } from "vitest";
import { allProducts } from "@/config/merchandiseConfig";
import { quoteAllIn } from "@/lib/allInPricing";

const byId = (id: string) => allProducts.find((p) => p.id === id)!;

describe("pricing review decisions (2026-11-12)", () => {
  it("prices the 30 oz Intrepid tumbler from ESP+ ($17.43 at 36), not the stale $73.35", () => {
    const p = byId("30-oz-full-color-intrepid-recycled-stainless-steel-tumbler-38806");
    expect(p.pricing!.catalog[0]).toMatchObject({ quantity: 36, price: 17.43 });
    expect(quoteAllIn(p.pricing!, 36).perUnit).toBeLessThan(40);
  });

  it("charges the decorated-grid difference on products the site priced from the blank grid", () => {
    expect(byId("iceman-premium-tarpaulin-cooler-03323").pricing!.fees.run).toBe(0.3);
    expect(byId("two-toned-27oz-stainless-steel-pop-straw-bottle-27537").pricing!.fees.run).toBe(
      0.5
    );
  });

  it("makes products whose ESP+ page is gone quote-only instead of pricing them on guesses", () => {
    const gone = allProducts.filter((p) => p.requestQuote);
    expect(gone.length).toBe(22);
    expect(byId("sugarfina-sea-salt-caramels-candy-cube-gift-bag-05077").requestQuote).toBe(true);
  });
});

describe("setup is charged once per item, never per unit or per color", () => {
  it("charges one $75 setup for 30 plaques split across two color lines", async () => {
    const { priceCart } = await import("@/lib/cartPricing");
    const p = byId("clear-desk-plaque-full-color-with-slotted-base-23973");
    const lookup = () => ({ ...p, tiers: p.priceTiers });
    const split = priceCart(
      [
        { productId: p.id, color: "A", quantity: 15 },
        { productId: p.id, color: "B", quantity: 15 },
      ],
      lookup
    );
    const whole = quoteAllIn(p.pricing!, 30);
    expect(split.products[0].quote.setup).toBe(75);
    expect(split.subtotal).toBe(whole.total);
    // 30 units x catalog + ONE setup + shipping: setup is not multiplied by the units
    expect(whole.total).toBeCloseTo(30 * whole.catalogUnit + 75 + whole.shipping + whole.run, 2);
  });
});
