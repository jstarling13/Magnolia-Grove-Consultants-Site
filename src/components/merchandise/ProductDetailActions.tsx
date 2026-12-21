"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { useCart } from "@/components/merchandise/CartContext";
import { useProductSelection } from "@/components/merchandise/ProductSelectionContext";
import { useQuantityDraft } from "@/hooks/useQuantityDraft";
import { cleanColorName } from "@/lib/colorSwatches";
import { minimumOrderQuantity } from "@/lib/cartPricing";
import { SETUP_ONCE_NOTE, breakdownLine } from "@/lib/allInPricing";
import { trackAddToCart, trackViewItem } from "@/lib/merchAnalytics";
import {
  formatPrice,
  formatQuantity,
  nextTier,
  quoteFor,
  tierForQuantity,
  type CatalogProduct,
} from "@/lib/merchCatalog";

export default function ProductDetailActions({ product }: { product: CatalogProduct }) {
  const { items, addItem } = useCart();
  const { selectedColor, requireColor } = useProductSelection();
  const minQuantity = minimumOrderQuantity(product);
  // The last whole quantity the box held; pricing follows it while the box is mid-edit.
  const [quantity, setQuantity] = useState(product.tiers[0].quantity);
  // Why the last add was refused (below the minimum, or nothing entered).
  const [quantityError, setQuantityError] = useState("");
  const quantityRef = useRef<HTMLInputElement>(null);
  // What the last add put in the cart, for the confirmation line.
  const [added, setAdded] = useState<{ color?: string; quantity: number } | null>(null);

  // Volume pricing counts every color of this product already in the cart, so
  // the price shown here matches what the cart will charge after the add.
  const inCart = useMemo(
    () =>
      items
        .filter((item) => item.productId === product.id)
        .reduce((sum, item) => sum + item.quantity, 0),
    [items, product.id]
  );
  const combined = quantity + inCart;
  const activeTier = useMemo(() => tierForQuantity(product, combined), [product, combined]);
  // Only prompt for a bigger order when it really lowers the all-in price: whole-carton shipping
  // can make a higher break cost slightly more per unit.
  const upcomingTier = useMemo(() => {
    const next = nextTier(product, combined);
    return next && next.price < quoteFor(product, combined).perUnit ? next : undefined;
  }, [product, combined]);
  // Setup and shipping are charged once per product order, so the quote covers every unit of
  // this product: what is already in the cart plus what is being added.
  const quote = useMemo(() => quoteFor(product, combined), [product, combined]);

  useEffect(() => {
    trackViewItem(product);
  }, [product]);

  // Picking a different color starts a new add, so drop the old confirmation.
  useEffect(() => {
    setAdded(null);
  }, [selectedColor]);

  // Volume pricing and the minimum count units already in the cart, so only
  // the shortfall has to be added here.
  const neededNow = Math.max(1, minQuantity - inCart);

  const shortfallMessage =
    inCart > 0
      ? `The minimum order is ${formatQuantity(minQuantity)} units across all colors, and you already have ${formatQuantity(inCart)} in your cart. Enter ${formatQuantity(neededNow)} or more.`
      : `The minimum order is ${formatQuantity(minQuantity)} units. Enter ${formatQuantity(minQuantity)} or more.`;

  // The quantity is committed (and prices follow it) when the box is left, on
  // Enter, or from the stepper arrows, never while the shopper is still typing.
  const field = useQuantityDraft({
    value: quantity,
    min: neededNow,
    belowMinMessage: shortfallMessage,
    onEdit: () => {
      setQuantityError("");
      setAdded(null);
    },
    onCommit: (next) => {
      setQuantity(next);
      setQuantityError("");
      setAdded(null);
    },
  });

  function refuse(message: string) {
    setQuantityError(message);
    setAdded(null);
    quantityRef.current?.focus();
  }

  function handleAddToCart() {
    if (field.parsed.kind !== "ok") {
      refuse(
        neededNow > 1
          ? `Enter a quantity of ${formatQuantity(neededNow)} or more.`
          : "Enter a quantity of at least 1."
      );
      return;
    }
    // Use what the box says: the button can be clicked before the box has blurred.
    const amount = field.parsed.value;
    if (amount + inCart < minQuantity) {
      refuse(shortfallMessage);
      return;
    }
    if (!requireColor()) return;
    setQuantityError("");
    field.clearMessage();
    setQuantity(amount);
    const unitPrice = quoteFor(product, amount + inCart).perUnit;
    addItem(product.id, amount, selectedColor);
    trackAddToCart({ product, color: selectedColor, quantity: amount, unitPrice });
    setAdded({ color: selectedColor, quantity: amount });
  }

  const singleTier = product.tiers.length === 1;
  const inlineMessage = quantityError || field.message;

  return (
    <div
      id="order"
      className="mt-8 scroll-mt-28 rounded-lg border border-line bg-cream-100/60 p-5 sm:p-6"
    >
      <h2 className="font-heading text-lg text-onyx">Add to your order</h2>

      <div className="mt-4 grid grid-cols-[auto_1fr] items-end gap-x-5 gap-y-1">
        <div>
          <label
            htmlFor="quantity"
            className="block text-xs font-semibold uppercase tracking-wide text-onyx/60"
          >
            Quantity
          </label>
          <input
            {...field.inputProps}
            ref={quantityRef}
            id="quantity"
            type="number"
            inputMode="numeric"
            min={neededNow}
            aria-invalid={Boolean(quantityError)}
            aria-describedby={
              [minQuantity > 1 ? "quantity-minimum" : "", inlineMessage ? field.messageId : ""]
                .filter(Boolean)
                .join(" ") || undefined
            }
            className="mt-2 w-28 rounded-md border border-line-strong bg-cream px-3 py-2.5 text-sm text-onyx focus:outline-none focus:ring-2 focus:ring-gold-text"
          />
          {minQuantity > 1 && (
            <p id="quantity-minimum" className="mt-1.5 text-xs font-medium text-onyx/80">
              Minimum order: {formatQuantity(minQuantity)} units
            </p>
          )}
        </div>
        <div className="pb-0.5 text-right">
          {selectedColor && (
            <p className="text-xs font-medium text-onyx/70" data-testid="selected-color">
              {cleanColorName(selectedColor)} x {formatQuantity(quantity)}
            </p>
          )}
          <p className="text-xs text-onyx/60">
            {formatPrice(quote.perUnit)} each, all-in
            {singleTier ? "" : ` at ${formatQuantity(activeTier.quantity)}+`}
          </p>
          <p className="font-heading text-2xl font-bold leading-tight text-onyx">
            {formatPrice(quote.total)}
          </p>
          <p className="text-xs text-onyx/60">for {formatQuantity(combined)} units</p>
        </div>
      </div>

      <p className="mt-3 text-xs leading-5 text-onyx/70" data-testid="price-breakdown">
        {breakdownLine(quote)}
        {quote.estimated && " (shipping and setup estimated)"}
        {quote.setup > 0 && <span className="block">{SETUP_ONCE_NOTE}</span>}
      </p>

      {inlineMessage && (
        <p
          id={field.messageId}
          role="alert"
          className="mt-3 text-sm font-semibold leading-5 text-red-700"
        >
          {inlineMessage}
        </p>
      )}

      <p className="mt-3 min-h-[1.25rem] text-xs leading-5 text-onyx/60">
        {upcomingTier
          ? `Order ${formatQuantity(upcomingTier.quantity)}+ units to lower the all-in price to ${formatPrice(upcomingTier.price)} per unit.`
          : singleTier
            ? ""
            : "You are at our best price for this item."}
        {inCart > 0 && ` Includes the ${formatQuantity(inCart)} already in your cart.`}
      </p>

      <button
        type="button"
        onClick={handleAddToCart}
        className="mt-4 inline-flex w-full items-center justify-center rounded-md bg-cta px-6 py-3.5 text-sm font-semibold text-cta-ink transition-colors hover:bg-cta-hover focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-gold-dark"
      >
        Add to Cart
      </button>

      <div role="status" className="mt-3 min-h-[1.25rem] text-sm text-onyx/70">
        {added && (
          <>
            <p className="font-semibold text-onyx">
              {added.color
                ? `Added to cart: ${cleanColorName(added.color)} x ${formatQuantity(added.quantity)}`
                : `Added to cart: ${formatQuantity(added.quantity)} units`}
            </p>
            <p className="mt-1">
              <Link
                href="/merchandise/cart"
                className="font-semibold text-gold-text hover:underline"
              >
                View cart →
              </Link>
              <span className="text-onyx/60">
                {" "}
                {product.colors && product.colors.length > 1
                  ? "or keep shopping. Pick another color to add it as its own line."
                  : "or keep shopping."}
              </span>
            </p>
          </>
        )}
      </div>
    </div>
  );
}
