import { describe, expect, it } from "vitest";
import feesJson from "@/config/productFees.json";
import { products } from "@/config/merchandiseConfig";

// productFees.json ships to browsers (cart and product pages), so it may carry only the figures a
// customer's breakdown shows. Costs, suppliers and ESP ids live in the server-only productCosts.json.
const ALLOWED = [
  "setup",
  "run",
  "perCarton",
  "billableLb",
  "unitLb",
  "estimated",
  "qur",
  "catalog",
];

describe("public fee data", () => {
  const fees = feesJson as Record<string, Record<string, unknown>>;

  it("carries only customer-safe fields", () => {
    for (const [slug, entry] of Object.entries(fees)) {
      for (const key of Object.keys(entry)) {
        expect(ALLOWED, `${slug} has unexpected key ${key}`).toContain(key);
      }
    }
  });

  it("has sane figures", () => {
    for (const [slug, entry] of Object.entries(fees)) {
      if (entry.setup !== undefined) expect(entry.setup as number, slug).toBeGreaterThanOrEqual(0);
      if (entry.perCarton !== undefined) {
        expect(entry.perCarton as number, slug).toBeGreaterThan(0);
        expect(entry.billableLb as number, slug).toBeGreaterThan(0);
        expect(
          entry.billableLb as number,
          `${slug} carton looks like bad data`
        ).toBeLessThanOrEqual(150);
      }
    }
  });

  it("every live product has pricing data, and none can show a price below its catalog price", () => {
    for (const product of products) {
      expect(product.pricing, product.id).toBeDefined();
      product.priceTiers.forEach((tier, i) => {
        expect(tier.price, product.id).toBeGreaterThanOrEqual(product.pricing!.catalog[i].price);
      });
    }
  });
});
