"use client";

import { useEffect, useRef, useState } from "react";
import type { VendorCollapseSection } from "@/types";
import { FOCUS_RING_ON_DARK } from "@/components/global/focusRing";

interface Props {
  section: VendorCollapseSection;
}

/* Fragmented state: each vendor runs its own line into a different point on
   the campaign, crossing the others on the way. Coordinates live in a
   100x100 box stretched to the diagram's width; vendor columns sit at
   10/30/50/70/90 and the campaign's top edge spans roughly 42 to 58 (ports stay inside 44 to 56). */
const VENDOR_X = [10, 30, 50, 70, 90];
const PORT_X = [53, 56, 44, 50, 47];
const TANGLED_PATHS = VENDOR_X.map(
  (x, i) => `M${x} 0 C ${x} 58, ${PORT_X[i]} 42, ${PORT_X[i]} 100`
);
/* Uneven speeds so the separate vendors visibly don't move together. */
const FLOW_SPEED = ["1.9s", "1.3s", "2.4s", "1.6s", "2.1s"];

/* Vendors sit out of line with each other; the team bar is perfectly level. */
const STAGGER = ["-10px", "6px", "-3px", "11px", "-7px"];

const EASE = "duration-500 ease-[cubic-bezier(0.22,1,0.36,1)]";
const TRAIL = ["Timeline", "Report", "Invoice"];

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
  const show = (visible: boolean) =>
    visible ? "opacity-100" : "pointer-events-none invisible opacity-0";

  return (
    <section className="section-padding texture-grid-dark relative overflow-hidden bg-onyx-100 text-white">
      <div className="container-grove relative">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <span className="eyebrow">{section.eyebrow}</span>
            <h2 className="mt-4 text-4xl text-white sm:text-5xl">{section.headline}</h2>
          </div>

          {/* Segmented control with a sliding gold indicator. */}
          <div
            role="group"
            aria-label="Compare working models"
            className="relative grid w-full grid-cols-2 border border-white/20 bg-black/40 p-1 sm:w-auto"
          >
            <span
              aria-hidden="true"
              className={`absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] bg-gradient-to-b from-gold-bright to-gold transition-transform ${EASE} ${
                unified ? "translate-x-full" : "translate-x-0"
              }`}
            />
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
                  className={`relative min-h-11 px-2 py-2 text-center font-sans text-[0.65rem] font-bold uppercase leading-tight tracking-[0.12em] transition-colors duration-300 sm:whitespace-nowrap sm:px-6 sm:text-xs ${
                    pressed ? "text-onyx" : "text-white/75 hover:text-white"
                  } ${FOCUS_RING_ON_DARK}`}
                >
                  {option.label}
                </button>
              );
            })}
          </div>
        </div>

        <figure ref={figureRef} className="relative mt-16">
          {/* Warm light behind the team once it comes together. */}
          <div
            aria-hidden="true"
            className={`pointer-events-none absolute left-1/2 top-0 h-[28rem] w-[min(60rem,100%)] -translate-x-1/2 -translate-y-24 transition-opacity ${EASE} ${
              unified ? "opacity-100" : "opacity-0"
            }`}
            style={{
              background:
                "radial-gradient(ellipse at center, rgb(212 188 150 / 0.14), transparent 62%)",
            }}
          />

          {/* Hub slot: "no single owner" vs the Magnolia Grove team. */}
          <div className="relative grid" aria-hidden="true">
            <div
              className={`mx-auto flex h-24 w-full max-w-xl items-center justify-center gap-4 border border-dashed border-white/25 bg-black/20 transition-all [grid-area:1/1] sm:h-28 ${EASE} ${show(
                !unified
              )}`}
            >
              <span className="h-px w-8 bg-white/20" />
              <span className="caps-label text-white/50">No Single Owner</span>
              <span className="h-px w-8 bg-white/20" />
            </div>
            <div
              className={`relative mx-auto flex h-24 w-full max-w-xl flex-col items-center justify-center border border-gold-bright/60 bg-gradient-to-b from-[#1d1912] to-[#0b0a08] shadow-[inset_0_1px_0_rgb(212_188_150/0.25),0_24px_60px_-18px_rgb(212_188_150/0.5)] transition-all [grid-area:1/1] sm:h-28 ${EASE} ${
                unified ? "translate-y-0 opacity-100" : "invisible -translate-y-2 opacity-0"
              }`}
            >
              {/* Gold corner brackets. */}
              {[
                "left-0 top-0 border-l-2 border-t-2",
                "right-0 top-0 border-r-2 border-t-2",
                "bottom-0 left-0 border-b-2 border-l-2",
                "bottom-0 right-0 border-b-2 border-r-2",
              ].map((corner) => (
                <span
                  key={corner}
                  className={`absolute -m-px h-4 w-4 border-gold-bright ${corner}`}
                />
              ))}
              <span className="caps-label text-[0.65rem] text-gold-bright/75">Your Whole Team</span>
              <span className="mt-1 font-heading text-3xl font-semibold uppercase leading-none tracking-[0.08em] text-gold-bright sm:text-5xl">
                {one.hubLabel}
              </span>
            </div>
          </div>

          {/* Stem from hub down to the team bar. */}
          <div aria-hidden="true" className="relative mx-auto h-7 w-px">
            <div
              className={`h-full w-px origin-top bg-gold-bright transition-transform ${EASE} ${
                unified ? "scale-y-100" : "scale-y-0"
              }`}
            />
          </div>

          {/* Five nodes: staggered separate vendors, or one level team bar. */}
          <ul
            className={`relative grid grid-cols-5 transition-[gap] ${EASE}`}
            style={{ gap: unified ? "0px" : "clamp(0.5rem, 2vw, 1.5rem)" }}
          >
            {fragmented.vendors.map((vendor, index) => (
              <li
                key={vendor}
                className={`relative flex h-16 items-center justify-center px-1 text-center transition-all ${EASE} ${
                  unified
                    ? `border-y border-white/15 bg-white/[0.06] ${
                        index === 0 ? "border-l" : "border-l border-l-white/10"
                      } ${index === 4 ? "border-r" : ""}`
                    : "border border-white/15 bg-gradient-to-b from-[#1c1c1c] to-[#0b0b0b] shadow-[inset_0_1px_0_rgb(255_255_255/0.06),0_12px_30px_-14px_rgb(0_0_0/0.9)]"
                }`}
                style={{ transform: `translateY(${unified ? "0px" : STAGGER[index]})` }}
              >
                {/* Gold rule across the top of the joined team bar. */}
                <span
                  aria-hidden="true"
                  className={`absolute inset-x-0 -top-px h-0.5 bg-gold-bright transition-opacity ${EASE} ${
                    unified ? "opacity-100" : "opacity-0"
                  }`}
                />
                <span
                  aria-hidden="true"
                  className={`absolute left-2.5 top-2 hidden font-sans text-[0.6rem] font-semibold tabular-nums tracking-[0.1em] transition-colors sm:block ${EASE} ${
                    unified ? "text-gold-bright/70" : "text-white/35"
                  }`}
                >
                  {String(index + 1).padStart(2, "0")}
                </span>
                <span className="font-sans text-[0.68rem] font-bold uppercase tracking-[0.08em] text-white sm:text-sm sm:tracking-[0.16em]">
                  {unified ? one.capabilities[index] : vendor}
                </span>
              </li>
            ))}
          </ul>

          {/* Paper trails and connectors share one fixed-height stage. */}
          <div aria-hidden="true" className="relative h-36 sm:h-56">
            {/* Five separate paper trails. */}
            <div
              className={`absolute inset-x-0 top-4 hidden grid-cols-5 gap-6 transition-opacity sm:grid ${EASE} ${show(
                !unified
              )}`}
            >
              {fragmented.vendors.map((vendor, index) => (
                <div key={vendor} className="flex flex-col items-center gap-1.5">
                  {TRAIL.map((item) => (
                    <span
                      key={item}
                      className="font-sans text-[0.65rem] uppercase tracking-[0.12em] text-white/45"
                    >
                      {item}{" "}
                      <span className="tabular-nums text-white/70">
                        {String(index + 1).padStart(2, "0")}
                      </span>
                    </span>
                  ))}
                </div>
              ))}
            </div>

            <svg
              viewBox="0 0 100 100"
              preserveAspectRatio="none"
              className="absolute inset-x-0 bottom-0 h-24 w-full sm:h-32"
            >
              <g className={`transition-opacity ${EASE} ${unified ? "opacity-0" : "opacity-100"}`}>
                {TANGLED_PATHS.map((d) => (
                  <path
                    key={d}
                    d={d}
                    fill="none"
                    stroke="rgb(255 255 255 / 0.2)"
                    strokeWidth="1"
                    vectorEffect="non-scaling-stroke"
                  />
                ))}
                {TANGLED_PATHS.map((d, i) => (
                  <path
                    key={`flow-${d}`}
                    d={d}
                    fill="none"
                    stroke="rgb(255 255 255 / 0.55)"
                    strokeWidth="1.25"
                    strokeLinecap="round"
                    vectorEffect="non-scaling-stroke"
                    className="flow-dash"
                    style={{ animationDuration: FLOW_SPEED[i] }}
                  />
                ))}
              </g>
            </svg>

            {/* One gold line from the team to the campaign. */}
            <div
              className={`absolute inset-y-0 left-1/2 w-0.5 origin-top -translate-x-1/2 bg-gradient-to-b from-gold-bright via-gold-bright to-gold transition-transform ${EASE} ${
                unified ? "scale-y-100" : "scale-y-0"
              }`}
            />

            {/* The shared paper trail sits on the line. */}
            <div
              className={`absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 transition-all ${EASE} ${
                unified ? "scale-100 opacity-100" : "invisible scale-95 opacity-0"
              }`}
            >
              <ul className="flex items-center divide-x divide-gold-bright/25 border border-gold-bright/50 bg-onyx shadow-[0_10px_30px_-10px_rgb(0_0_0/0.9)]">
                {TRAIL.map((item) => (
                  <li
                    key={item}
                    className="whitespace-nowrap px-2.5 py-2 font-sans text-[0.6rem] font-semibold uppercase tracking-[0.14em] text-gold-bright sm:px-5 sm:py-2.5 sm:text-xs"
                  >
                    One {item}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div
            className={`relative mx-auto flex h-16 max-w-[14rem] items-center justify-center border bg-onyx transition-all ${EASE} ${
              unified
                ? "border-gold-bright shadow-[0_0_0_4px_rgb(212_188_150/0.08),0_0_40px_-6px_rgb(212_188_150/0.45)]"
                : "border-white/25"
            }`}
          >
            <span className="font-sans text-sm font-bold uppercase tracking-[0.24em] text-white">
              {section.clientLabel}
            </span>
          </div>

          <figcaption
            aria-live="polite"
            className="mx-auto mt-12 flex min-h-[4.5rem] max-w-2xl items-start justify-center text-center"
          >
            <span
              className={`text-balance text-lg leading-relaxed sm:text-xl ${
                unified ? "font-medium text-white" : "text-white/75"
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
