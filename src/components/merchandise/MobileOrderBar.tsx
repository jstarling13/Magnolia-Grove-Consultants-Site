"use client";

import { useEffect, useState } from "react";
import { FOCUS_RING } from "@/components/global/focusRing";

interface MobileOrderBarProps {
  /** Id of the order box this bar jumps to. */
  targetId: string;
  /** Short price line, e.g. "From $4.15 per unit, all-in". */
  priceLabel: string;
}

/**
 * Phones only: the order box sits below the photo, description and price
 * table, so this bar keeps the price and a way to it on screen. It shows only
 * while the order box is still below the viewport, and hides once the
 * visitor reaches it (or scrolls past it).
 */
export default function MobileOrderBar({ targetId, priceLabel }: MobileOrderBarProps) {
  const [show, setShow] = useState(false);

  useEffect(() => {
    const target = document.getElementById(targetId);
    if (!target) return;
    const observer = new IntersectionObserver(([entry]) => {
      setShow(!entry.isIntersecting && entry.boundingClientRect.top > 0);
    });
    observer.observe(target);
    return () => observer.disconnect();
  }, [targetId]);

  const jump = () => {
    const target = document.getElementById(targetId);
    if (!target) return;
    target.scrollIntoView({ behavior: "smooth", block: "start" });
    target.querySelector<HTMLInputElement>("input")?.focus({ preventScroll: true });
  };

  return (
    <div
      className={`fixed inset-x-0 bottom-0 z-40 border-t border-gold/25 bg-cream/95 px-4 pb-[max(0.75rem,env(safe-area-inset-bottom))] pt-3 shadow-[0_-8px_24px_-12px_rgba(0,0,0,0.25)] backdrop-blur transition-transform duration-200 motion-reduce:transition-none lg:hidden ${
        show ? "translate-y-0" : "pointer-events-none translate-y-full"
      }`}
      aria-hidden={!show}
    >
      <div className="mx-auto flex max-w-xl items-center justify-between gap-4">
        <p className="text-sm font-semibold text-onyx">{priceLabel}</p>
        <button
          type="button"
          onClick={jump}
          tabIndex={show ? 0 : -1}
          className={`shrink-0 rounded-md bg-gold px-5 py-3 text-sm font-semibold text-onyx hover:bg-gold-bright ${FOCUS_RING}`}
        >
          Order now
        </button>
      </div>
    </div>
  );
}
