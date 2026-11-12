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
