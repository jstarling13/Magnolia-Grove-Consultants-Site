"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import type { VendorCollapseSection } from "@/types";
import { FOCUS_RING_ON_DARK } from "@/components/global/focusRing";

interface Props {
  section: VendorCollapseSection;
}

/* Print palette for this figure: ink canvas, card stock, parchment, brass. */
const BRASS = "#C5A059";
const RULE = "rgb(236 230 216 / 0.24)";
const RULE_DIM = "rgb(236 230 216 / 0.14)";

/* Column centers. The five columns are equal with no grid gap (spacing in
   the separate-vendor state is an inner margin), so centers are exact. */
const COLS = [0, 1, 2, 3, 4];
const colX = (i: number) => 10 + i * 20;
const CENTER = 2;

const EASE = "duration-300 ease-out";
const PAPER_GRAIN =
  "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")";

function VLine({
  x,
  top = "0%",
  bottom = "0%",
  color,
  dashed = false,
}: {
  x: number;
  top?: string;
  bottom?: string;
  color: string;
  dashed?: boolean;
}) {
  return (
    <span
      className={`absolute w-0 border-l transition-colors ${EASE} ${dashed ? "border-dashed" : "border-solid"}`}
      style={{ left: `calc(${x}% - 0.5px)`, top, bottom, borderColor: color }}
    />
  );
}

function Node({ x, y, color }: { x: number; y: string; color: string }) {
  return (
    <span
      className={`absolute h-[5px] w-[5px] transition-colors ${EASE}`}
      style={{
        left: `calc(${x}% - 2.5px)`,
        top: `calc(${y} - 2.5px)`,
        backgroundColor: color,
      }}
    />
  );
}

/** Sets chosen words of a sentence in italic brass serif. */
function emphasize(text: string, words: string[]): ReactNode[] {
  if (words.length === 0) return [text];
  const escaped = words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const pattern = new RegExp(`(${escaped.join("|")})`, "gi");
  return text.split(pattern).map((part, i) =>
    i % 2 === 1 ? (
      <em key={i} className="italic text-[#C5A059]">
        {part}
      </em>
    ) : (
      part
    )
  );
}

function RegistrationMark() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
      <circle cx="7" cy="7" r="4" fill="none" stroke="currentColor" strokeWidth="1" />
      <path d="M7 0V14M0 7H14" stroke="currentColor" strokeWidth="1" />
    </svg>
  );
}

/**
 * Signature figure, drawn like a print proof: five separate vendors each
 * running their own line into the campaign, versus one Magnolia Grove team
 * whose disciplines feed a single collector bus. The toggle drives it; the
 * first time the figure is in view it switches to the team view once (unless
 * the user already chose, or prefers reduced motion). Every row has a fixed
 * height and both captions share one grid cell, so switching never shifts
 * the layout. In the team view, hovering or focusing a discipline lights its
 * path and says what it adds to the plan.
 */
export default function VendorComparison({ section }: Props) {
  const [unified, setUnified] = useState(false);
  const [active, setActive] = useState<number | null>(null);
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
      { threshold: 0.5 }
    );
    observer.observe(node);
    return () => {
      observer.disconnect();
      if (timer) clearTimeout(timer);
    };
  }, []);

  const choose = (value: boolean) => {
    touched.current = true;
    setActive(null);
    setUnified(value);
  };

  const { fragmented, unified: one } = section;
  const show = (visible: boolean) =>
    `transition-opacity ${EASE} ${visible ? "opacity-100" : "pointer-events-none invisible opacity-0"}`;

  /* In the team view every path is brass until one discipline is picked;
     then only that discipline's path stays lit. */
  const pathColor = (i: number) => (active === null || active === i ? BRASS : RULE_DIM);
  const busColor = (segment: number) => {
    if (active === null) return BRASS;
    const lo = Math.min(active, CENTER);
    const hi = Math.max(active, CENTER);
    return segment >= lo && segment < hi ? BRASS : RULE_DIM;
  };

  const [ownerLabelF, ownerValueF] = fragmented.ownerNote.split(": ");
  const [ownerLabelU, ownerValueU] = one.ownerNote.split(": ");
  const clientNote = unified
    ? active !== null
      ? one.notes[active]
      : one.clientNote
    : fragmented.clientNote;
  const liveCaption = unified ? one.caption : fragmented.caption;

  return (
    <section className="section-padding relative overflow-hidden bg-[#121311] text-[#ECE6D8]">
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 z-10 opacity-[0.05] mix-blend-screen"
        style={{ backgroundImage: PAPER_GRAIN }}
      />

      <div className="container-grove relative">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <span className="caps-label text-[#C5A059]">{section.eyebrow}</span>
            <h2 className="mt-4 text-4xl text-[#ECE6D8] sm:text-5xl">{section.headline}</h2>
          </div>

          <div
            role="group"
            aria-label="Compare working models"
            className="relative grid w-full grid-cols-2 border border-[#ECE6D8]/25 p-1 sm:w-auto"
          >
            <span
              aria-hidden="true"
              className={`absolute inset-y-1 left-1 w-[calc(50%-0.25rem)] bg-[#ECE6D8] transition-transform ${EASE} ${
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
                  className={`relative min-h-11 px-2 py-2 text-center font-sans text-[0.7rem] font-semibold leading-tight transition-colors sm:whitespace-nowrap sm:px-6 sm:text-sm ${EASE} ${
                    pressed ? "text-[#121311]" : "text-[#ECE6D8]/75 hover:text-[#ECE6D8]"
                  } ${FOCUS_RING_ON_DARK}`}
                >
                  {option.label}
                </button>
              );
            })}
          </div>
        </div>

        <figure ref={figureRef} className="mt-14 border border-[#ECE6D8]/25">
          {/* Proof header. */}
          <div className="flex items-center justify-between border-b border-[#ECE6D8]/15 px-4 py-3 text-[#ECE6D8]/65 sm:px-8">
            <p className="font-sans text-xs tracking-[0.04em]">{section.figureLabel}</p>
            <RegistrationMark />
          </div>

          <div className="px-4 pb-6 pt-6 sm:px-8 sm:pb-8 sm:pt-8">
            {/* Owner: an empty dashed slot, or the Magnolia Grove masthead. */}
            <div className="grid" aria-hidden="true">
              <div
                className={`flex h-36 flex-col justify-center gap-2 border border-dashed border-[#ECE6D8]/30 px-5 [grid-area:1/1] sm:h-32 sm:flex-row sm:items-center sm:justify-between sm:px-8 ${show(
                  !unified
                )}`}
              >
                <span className="font-serif text-4xl italic leading-none text-[#ECE6D8]/60 sm:text-6xl">
                  {fragmented.ownerLabel}
                </span>
                <span className="flex flex-col sm:items-end">
                  <span className="font-sans text-xs text-[#ECE6D8]/60">{ownerLabelF}</span>
                  <span className="font-serif text-xl italic text-[#ECE6D8]/80 sm:text-2xl">
                    {ownerValueF}
                  </span>
                </span>
              </div>
              <div
                className={`flex h-36 flex-col justify-center gap-2 border border-[#ECE6D8] bg-[#ECE6D8] px-5 text-[#121311] [grid-area:1/1] sm:h-32 sm:flex-row sm:items-center sm:justify-between sm:px-8 ${show(
                  unified
                )}`}
              >
                <span className="font-serif text-5xl leading-none tracking-[-0.01em] sm:text-7xl">
                  {one.hubLabel}
                </span>
                <span className="flex flex-col sm:items-end">
                  <span className="font-sans text-xs text-[#121311]/70">{ownerLabelU}</span>
                  <span className="font-serif text-xl italic sm:text-2xl">{ownerValueU}</span>
                </span>
              </div>
            </div>

            {/* Masthead to each discipline. */}
            <div aria-hidden="true" className={`relative h-10 ${show(unified)}`}>
              {COLS.map((i) => (
                <span key={i}>
                  <VLine x={colX(i)} color={pathColor(i)} />
                  <Node x={colX(i)} y="0%" color={pathColor(i)} />
                  <Node x={colX(i)} y="100%" color={pathColor(i)} />
                </span>
              ))}
            </div>

            {/* Disciplines. */}
            <ul className="grid grid-cols-5" onMouseLeave={() => setActive(null)}>
              {COLS.map((i) => {
                const name = unified ? one.capabilities[i] : fragmented.vendors[i];
                const scope = unified ? one.scopes[i] : fragmented.scopes[i];
                const lit = unified && active === i;
                const body = (
                  <>
                    <span
                      aria-hidden="true"
                      className={`absolute inset-x-0 top-0 h-0.5 bg-[#C5A059] transition-opacity ${EASE} ${
                        lit ? "opacity-100" : "opacity-0"
                      }`}
                    />
                    <span className="font-sans text-xs font-semibold text-[#ECE6D8] sm:text-lg">
                      {name}
                    </span>
                    <span className="mt-1 hidden font-sans text-xs text-[#ECE6D8]/60 sm:block">
                      {scope}
                    </span>
                  </>
                );
                const cell = `relative flex h-20 w-full flex-col items-center justify-center border border-[#ECE6D8]/25 bg-[#191A17] px-1 text-center transition-[margin] sm:h-24 ${EASE}`;
                return (
                  <li
                    key={i}
                    className={`transition-[margin] ${EASE} ${
                      unified ? (i > 0 ? "-ml-px" : "") : "mx-1 sm:mx-3"
                    }`}
                  >
                    {unified ? (
                      <button
                        type="button"
                        aria-describedby="vendor-client-note"
                        onMouseEnter={() => setActive(i)}
                        onFocus={() => setActive(i)}
                        onBlur={() => setActive(null)}
                        className={`${cell} hover:bg-[#1f201c] ${FOCUS_RING_ON_DARK}`}
                      >
                        {body}
                      </button>
                    ) : (
                      <div className={cell}>{body}</div>
                    )}
                  </li>
                );
              })}
            </ul>

            {/* Collection: five drops into one bus (team) or five loose lines. */}
            <div aria-hidden="true" className="relative h-16 sm:h-20">
              <div className={`absolute inset-0 ${show(!unified)}`}>
                {COLS.map((i) => (
                  <VLine key={i} x={colX(i)} color={RULE} dashed />
                ))}
              </div>
              <div className={`absolute inset-0 ${show(unified)}`}>
                {COLS.map((i) => (
                  <span key={i}>
                    <VLine x={colX(i)} bottom="30%" color={pathColor(i)} />
                    <Node x={colX(i)} y="0%" color={pathColor(i)} />
                    <Node x={colX(i)} y="70%" color={pathColor(i)} />
                  </span>
                ))}
                {[0, 1, 2, 3].map((seg) => (
                  <span
                    key={seg}
                    className={`absolute h-0 border-t transition-colors ${EASE}`}
                    style={{
                      left: `${colX(seg)}%`,
                      width: "20%",
                      top: "calc(70% - 0.5px)",
                      borderColor: busColor(seg),
                    }}
                  />
                ))}
                <VLine x={colX(CENTER)} top="70%" color={BRASS} />
                <Node x={colX(CENTER)} y="100%" color={BRASS} />
              </div>
            </div>

            {/* Paperwork: five separate sets, or one shared set. */}
            <div aria-hidden="true" className="relative h-16">
              <div className={`absolute inset-0 ${show(!unified)}`}>
                {COLS.map((i) => (
                  <VLine key={i} x={colX(i)} color={RULE} dashed />
                ))}
                <div className="absolute inset-0 hidden grid-cols-5 sm:grid">
                  {COLS.map((i) => (
                    <div key={i} className="flex flex-col items-center justify-center">
                      <span className="bg-[#121311] px-2 text-center font-sans text-[0.7rem] leading-snug text-[#ECE6D8]/65">
                        Timeline {i + 1}
                        <br />
                        Report {i + 1}
                        <br />
                        Invoice {i + 1}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
              <div
                className={`absolute inset-y-0 left-1/2 grid w-full max-w-xl -translate-x-1/2 grid-cols-3 border border-[#ECE6D8]/25 bg-[#191A17] ${show(
                  unified
                )}`}
              >
                {["One timeline", "One report", "One invoice"].map((item, index) => (
                  <span
                    key={item}
                    className={`flex items-center justify-center px-1 text-center font-sans text-xs font-medium text-[#ECE6D8] sm:text-sm ${
                      index > 0 ? "border-l border-[#ECE6D8]/25" : ""
                    }`}
                  >
                    {item}
                  </span>
                ))}
              </div>
            </div>

            {/* Into the campaign. */}
            <div aria-hidden="true" className="relative h-10">
              <div className={`absolute inset-0 ${show(!unified)}`}>
                {COLS.map((i) => (
                  <span key={i}>
                    <VLine x={colX(i)} color={RULE} dashed />
                    <Node x={colX(i)} y="100%" color="rgb(236 230 216 / 0.6)" />
                  </span>
                ))}
              </div>
              <div className={`absolute inset-0 ${show(unified)}`}>
                <VLine x={colX(CENTER)} color={BRASS} />
                <Node x={colX(CENTER)} y="0%" color={BRASS} />
                <Node x={colX(CENTER)} y="100%" color={BRASS} />
              </div>
            </div>

            {/* Campaign band. */}
            <div className="flex h-24 flex-col justify-center gap-1 border border-[#ECE6D8]/25 px-5 sm:h-16 sm:flex-row sm:items-center sm:justify-between sm:px-8">
              <span className="font-sans text-sm font-semibold uppercase tracking-[0.14em] text-[#ECE6D8]">
                {section.clientLabel}
              </span>
              <span
                id="vendor-client-note"
                className={`font-sans text-xs transition-colors sm:text-sm ${EASE} ${
                  unified && active !== null ? "text-[#C5A059]" : "text-[#ECE6D8]/65"
                }`}
              >
                {clientNote}
              </span>
            </div>
          </div>

          {/* Caption. Both versions share one cell so the height never changes. */}
          <figcaption className="border-t border-[#ECE6D8]/15 px-4 py-6 sm:px-8 sm:py-8">
            <span className="sr-only" aria-live="polite">
              {liveCaption}
            </span>
            <div className="grid" aria-hidden="true">
              {[
                { on: !unified, text: fragmented.caption, words: fragmented.emphasis },
                { on: unified, text: one.caption, words: one.emphasis },
              ].map((c) => (
                <p
                  key={c.text}
                  data-caption={c.on ? "current" : undefined}
                  className={`max-w-4xl text-balance font-serif text-2xl leading-snug text-[#ECE6D8] [grid-area:1/1] sm:text-4xl ${show(
                    c.on
                  )}`}
                >
                  {emphasize(c.text, c.words)}
                </p>
              ))}
            </div>
          </figcaption>
        </figure>
      </div>
    </section>
  );
}
