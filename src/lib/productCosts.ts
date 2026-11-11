import "server-only";
import costsJson from "./productCosts.json";

/**
 * Backend-only cost side of a product (the supplier's net cost per quantity break and the
 * setup cost), built by scripts/buildProductFees.mjs from the ESP+ fee collection. Used only
 * for the internal order email. Never import this from a client component.
 */
interface ProductCost {
  setupCost: number | null;
  netCost: [quantity: number, netCost: number][];
}

const costs = costsJson as unknown as Record<string, ProductCost>;

export function costForProduct(
  productId: string,
  quantity: number
): { netUnit: number; setupCost: number } | undefined {
  const entry = costs[productId];
  if (!entry || entry.netCost.length === 0) return undefined;
  let netUnit: number | undefined;
  for (const [qty, net] of [...entry.netCost].sort((a, b) => a[0] - b[0])) {
    if (quantity >= qty) netUnit = net;
  }
  netUnit ??= [...entry.netCost].sort((a, b) => a[0] - b[0])[0][1];
  return { netUnit, setupCost: entry.setupCost ?? 0 };
}
