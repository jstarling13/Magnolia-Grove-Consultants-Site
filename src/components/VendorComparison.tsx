"use client";

import { useEffect, useRef, useState } from "react";
import type { VendorCollapseSection } from "@/types";
import { FOCUS_RING_ON_DARK } from "@/components/global/focusRing";

interface Props {
  section: VendorCollapseSection;
}

/* Fragmented state: five dashed lines tangling on their way to the client.
   Coordinates are in a 100x100 box stretched to the diagram's width. */
const TANGLED_PATHS = [
  "M10 0 C 10 45, 78 38, 50 100",
  "M30 0 C 30 60, 86 30, 50 100",
  "M50 0 C 50 30, 6 62, 50 100",
  "M70 0 C 70 55, 14 36, 50 100",
  "M90 0 C 90 40, 24 58, 50 100",
];

/* Small offsets so the separate vendors sit out of line with each other. */
const SCATTER = [
  "translate(0, -6px) rotate(-1.5deg)",
  "translate(0, 5px) rotate(1deg)",
  "translate(0, -2px) rotate(-0.5deg)",
  "translate(0, 7px) rotate(1.5deg)",
  "translate(0, -5px) rotate(-1deg)",
];

/**
 * Signature interaction: five disconnected vendors pulling on a campaign,
 * collapsing into one Magnolia Grove team. A toggle drives it; the first
 * time the diagram is in view it collapses on its own once (unless the user
 * already chose, or prefers reduced motion). Both states occupy identical
 * space, so switching never shifts the layout.
 */
export default function VendorComparison({ section }: Props) {
  const [unified, setUnified] = useState(false);
  const touched = useRef(false);
  const figureRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const node = figureRef.current;
    if (!node || typeof IntersectionObserver === "undefined") return;
    if (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) return;

    let timer: ReturnType<typeof setTimeout> | undefined;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return;
        observer.disconnect();
        timer = setTimeout(() => {
          if (!touched.current) setUnified(true);
        }, 1200);
      },
      { threshold: 0.6 }
    );
    observer.observe(node);
    return () => {
      observer.disconnect();
      if (timer) clearTimeout(timer);
    };
  }, []);

  const choose = (value: boolean) => {
    touched.current = true;
    setUnified(value);
  };

  const { fragmented, unified: one } = section;
  const ease = "transition-all duration-[400ms] ease-[cubic-bezier(0.22,1,0.36,1)]";

  return (
    <section className="section-padding texture-grid-dark bg-forest-950 text-white">
      <div className="container-grove">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <span className="eyebrow">{section.eyebrow}</span>
            <h2 className="mt-4 text-4xl text-white sm:text-5xl">{section.headline}</h2>
          </div>

          <div
            role="group"
            aria-label="Compare working models"
            className="inline-flex w-full border border-white/30 sm:w-auto"
          >
            {[
              { label: fragmented.toggleLabel, value: false },
              { label: one.toggleLabel, value: true },
            ].map((option) => {
              const pressed = unified === option.value;
              return (
                <button
                  key={option.label}
                  type="button"
                  aria-pressed={pressed}
                  onClick={() => choose(option.value)}
                  className={`min-h-11 flex-1 px-4 py-3 font-mono text-xs font-bold uppercase tracking-[0.12em] transition-colors duration-200 sm:flex-none sm:px-6 ${
                    pressed ? "bg-gold-bright text-onyx" : "text-white hover:bg-white/10"
                  } ${FOCUS_RING_ON_DARK}`}
                >
                  {option.label}
                </button>
              );
            })}
          </div>
        </div>

        <figure ref={figureRef} className="mt-14">
          {/* Hub slot: "no single owner" vs the Magnolia Grove team. */}
          <div className="grid" aria-hidden="true">
            <div
              className={`mx-auto flex h-14 w-full max-w-md items-center justify-center border border-dashed border-white/40 [grid-area:1/1] ${ease} ${
                unified ? "invisible opacity-0" : "opacity-100"
              }`}
            >
              <span className="mono-label text-white/65">No Single Owner</span>
            </div>
            <div
              className={`mx-auto flex h-14 w-full max-w-md items-center justify-center border border-gold-bright bg-gold-bright [grid-area:1/1] ${ease} ${
                unified ? "opacity-100" : "invisible -translate-y-2 opacity-0"
              }`}
            >
              <span className="font-mono text-sm font-bold uppercase tracking-[0.2em] text-onyx">
                {one.hubLabel}
              </span>
            </div>
          </div>

          {/* Short stem from hub to the team bar. */}
          <div aria-hidden="true" className="mx-auto h-6 w-px">
            <div
              className={`h-full w-px ${ease} ${unified ? "bg-gold-bright" : "bg-transparent"}`}
            />
          </div>

          {/* Five nodes: scattered vendors, or one joined team bar. */}
          <ul
            className={`grid grid-cols-5 ${ease}`}
            style={{ gap: unified ? "0px" : "clamp(0.5rem, 2vw, 1.5rem)" }}
          >
            {fragmented.vendors.map((vendor, index) => (
              <li
                key={vendor}
                className={`flex h-14 items-center justify-center border px-1 text-center ${ease} ${
                  unified
                    ? `border-white/40 bg-white/10 ${index > 0 ? "border-l-0" : ""}`
                    : "border-white/40 bg-forest-900"
                }`}
                style={{ transform: unified ? "none" : SCATTER[index] }}
              >
                <span className="font-mono text-[0.7rem] font-bold uppercase tracking-[0.08em] text-white sm:text-sm sm:tracking-[0.14em]">
                  {unified ? one.capabilities[index] : vendor}
                </span>
              </li>
            ))}
          </ul>

          {/* Under the nodes: five separate paper trails, or one shared one. */}
          <div className="mt-3 hidden sm:grid" aria-hidden="true">
            <div
              className={`grid grid-cols-5 gap-6 [grid-area:1/1] ${ease} ${
                unified ? "invisible opacity-0" : "opacity-100"
              }`}
            >
              {fragmented.vendors.map((vendor, index) => (
                <div key={vendor} className="flex flex-col items-center gap-1">
                  {["Timeline", "Report", "Invoice"].map((item) => (
                    <span key={item} className="font-mono text-[0.7rem] uppercase text-white/65">
                      {item} {String(index + 1).padStart(2, "0")}
                    </span>
                  ))}
                </div>
              ))}
            </div>
            <div
              className={`flex items-center justify-center gap-6 [grid-area:1/1] ${ease} ${
                unified ? "opacity-100" : "invisible opacity-0"
              }`}
            >
              {["One Timeline", "One Report", "One Invoice"].map((item) => (
                <span key={item} className="mono-label text-gold-bright">
                  {item}
                </span>
              ))}
            </div>
          </div>

          {/* Connectors to the client. */}
          <svg
            aria-hidden="true"
            viewBox="0 0 100 100"
            preserveAspectRatio="none"
            className="mt-2 block h-24 w-full sm:h-32"
          >
            <g className={`${ease} ${unified ? "opacity-0" : "opacity-100"}`}>
              {TANGLED_PATHS.map((d) => (
                <path
                  key={d}
                  d={d}
                  fill="none"
                  stroke="rgb(255 255 255 / 0.45)"
                  strokeWidth="1.25"
                  strokeDasharray="4 4"
                  vectorEffect="non-scaling-stroke"
                />
              ))}
            </g>
            <path
              d="M50 0 L50 100"
              fill="none"
              stroke="#d4bc96"
              strokeWidth="2"
              vectorEffect="non-scaling-stroke"
              className={`${ease} ${unified ? "opacity-100" : "opacity-0"}`}
            />
          </svg>

          <div
            className={`mx-auto flex h-14 max-w-[14rem] items-center justify-center border ${ease} ${
              unified ? "border-gold-bright" : "border-white/40"
            }`}
          >
            <span className="font-mono text-sm font-bold uppercase tracking-[0.2em] text-white">
              {section.clientLabel}
            </span>
          </div>

          <figcaption
            aria-live="polite"
            className="mx-auto mt-10 flex min-h-[4.5rem] max-w-2xl items-start justify-center text-center"
          >
            <span
              className={`text-balance text-lg leading-relaxed sm:text-xl ${
                unified ? "font-semibold text-white" : "text-white/80"
              }`}
            >
              {unified ? one.caption : fragmented.caption}
            </span>
          </figcaption>
        </figure>
      </div>
    </section>
  );
}
