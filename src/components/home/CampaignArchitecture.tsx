"use client";

import { useState, type CSSProperties, type ReactNode } from "react";
import type { CampaignArchitectureSection } from "@/types";
import { FOCUS_RING_ON_DARK } from "@/components/global/focusRing";

interface Props {
  section: CampaignArchitectureSection;
}

/* Console palette. Canvas and surface are one step apart; brass is the only
   accent and only appears on an active path, the nodes and the pulse. */
const CANVAS = "#10120F";
const SURFACE = "#151713";
const BRASS = "#C5A059";
const LINE = "rgb(232 222 197 / 0.10)";

const PAPER_GRAIN =
  "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\")";

/* Five equal columns, no gap, so module centers sit exactly here. */
const X = [10, 30, 50, 70, 90];
const ALL = [0, 1, 2, 3, 4];

const LABEL = "font-sans text-[0.65rem] font-semibold uppercase tracking-[0.2em]";
const HOVER = "duration-500 ease-out";
const DRAW = "duration-700 ease-[cubic-bezier(0.22,1,0.36,1)]";

/** A connector: a dim base rule plus a brass overlay that draws in. */
interface Segment {
  key: string;
  /** Percent box within its zone. */
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  /** Which modules light this segment. */
  by: number[];
  /** Where the brass draws from: the signal's direction of travel. */
  from: "top" | "left" | "right";
}

const v = (key: string, x: number, y1: number, y2: number, by: number[]): Segment => ({
  key,
  x1: x,
  y1,
  x2: x,
  y2,
  by,
  from: "top",
});
const h = (
  key: string,
  y: number,
  x1: number,
  x2: number,
  by: number[],
  from: "left" | "right"
): Segment => ({ key, x1, y1: y, x2, y2: y, by, from });

/* Command layer down to the modules. Signal fans out from the center. */
const TOP: Segment[] = [
  v("trunk", 50, 0, 22, ALL),
  h("r1", 22, 10, 30, [0], "right"),
  h("r2", 22, 30, 50, [0], "right"),
  h("r3", 22, 50, 70, [4], "left"),
  h("r4", 22, 70, 90, [4], "left"),
  v("strategy", 10, 22, 100, [0]),
  v("execution", 50, 22, 68, [1, 2, 3]),
  h("s1", 68, 30, 50, [1], "right"),
  h("s2", 68, 50, 70, [3], "left"),
  v("digital", 30, 68, 100, [1]),
  v("print", 50, 68, 100, [2]),
  v("web", 70, 68, 100, [3]),
  v("intelligence", 90, 22, 100, [4]),
];
const TOP_NODES: [number, number][] = [
  [50, 22],
  [10, 22],
  [90, 22],
  [50, 68],
  [30, 68],
  [70, 68],
  ...X.map((x) => [x, 100] as [number, number]),
];

/* Modules down into campaign control. Signal converges on the center. */
const BOTTOM: Segment[] = [
  ...X.map((x, i) => v(`drop${i}`, x, 0, 46, [i])),
  h("b1", 46, 10, 30, [0], "left"),
  h("b2", 46, 30, 50, [0, 1], "left"),
  h("b3", 46, 50, 70, [3, 4], "right"),
  h("b4", 46, 70, 90, [4], "right"),
  v("collect", 50, 46, 100, ALL),
];
const BOTTOM_NODES: [number, number][] = [
  ...X.map((x) => [x, 0] as [number, number]),
  ...X.map((x) => [x, 46] as [number, number]),
  [50, 100],
];

function segmentStyle(s: Segment): CSSProperties {
  const vertical = s.x1 === s.x2;
  return vertical
    ? { left: `calc(${s.x1}% - 0.5px)`, top: `${s.y1}%`, height: `${s.y2 - s.y1}%`, width: 1 }
    : { top: `calc(${s.y1}% - 0.5px)`, left: `${s.x1}%`, width: `${s.x2 - s.x1}%`, height: 1 };
}

function Connectors({ segments, lit }: { segments: Segment[]; lit: number[] }) {
  return (
    <>
      {segments.map((s) => {
        const on = lit.length > 0 && s.by.some((m) => lit.includes(m));
        const vertical = s.x1 === s.x2;
        const origin =
          s.from === "top" ? "origin-top" : s.from === "left" ? "origin-left" : "origin-right";
        return (
          <span key={s.key} className="absolute" style={{ ...segmentStyle(s), background: LINE }}>
            <span
              className={`absolute inset-0 transition-transform ${DRAW} ${origin} ${
                on ? "scale-100" : vertical ? "scale-y-0" : "scale-x-0"
              }`}
              style={{ background: BRASS }}
            />
          </span>
        );
      })}
    </>
  );
}

function Nodes({ points }: { points: [number, number][] }) {
  return (
    <>
      {points.map(([x, y]) => (
        <span
          key={`${x}-${y}`}
          className="absolute h-[3px] w-[3px]"
          style={{
            left: `calc(${x}% - 1.5px)`,
            top: `calc(${y}% - 1.5px)`,
            background: BRASS,
            opacity: 0.7,
          }}
        />
      ))}
    </>
  );
}

function Pulse({ delay }: { delay: string }) {
  return (
    <span
      className="signal-pulse absolute h-8 w-px"
      style={{
        left: "calc(50% - 0.5px)",
        animationDelay: delay,
        background: `linear-gradient(to bottom, transparent, ${BRASS})`,
      }}
    />
  );
}

/** Sets chosen words of a sentence in brass. */
function emphasize(text: string, words: string[]): ReactNode[] {
  if (words.length === 0) return [text];
  const escaped = words.map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  const pattern = new RegExp(`(${escaped.join("|")})`, "gi");
  return text.split(pattern).map((part, i) =>
    i % 2 === 1 ? (
      <em key={i} className="not-italic" style={{ color: BRASS }}>
        {part}
      </em>
    ) : (
      part
    )
  );
}

/**
 * The difference, drawn as a campaign-control console: one Magnolia Grove
 * command layer feeding strategy, execution and intelligence, five working
 * modules, and one point of campaign control. Quiet by default. Hovering,
 * focusing or tapping a module lights its path and prints the route in the
 * status line; the others dim slightly. Three motions only: the hover fade,
 * the path draw, and one slow pulse on the center line about every ten
 * seconds. Reduced motion removes the pulse and makes the rest instant.
 */
export default function CampaignArchitecture({ section }: Props) {
  const [active, setActive] = useState<number | null>(null);
  const { hub, layers, modules, annotations, control, payoff } = section;

  const lit = active === null ? [] : modules[active].lights;
  const route = active === null ? control.idlePath : modules[active].path;
  const layerLit = (modulesInLayer: number[]) => modulesInLayer.some((m) => lit.includes(m));
  const moduleTone = (i: number) =>
    active === null || lit.includes(i) ? "opacity-100" : "opacity-[0.82]";

  const pick = (i: number) => setActive(i);
  const clear = () => setActive(null);
  const toggle = (i: number) => setActive((cur) => (cur === i ? null : i));

  const moduleBody = (i: number) => {
    const m = modules[i];
    const on = lit.includes(i);
    return (
      <>
        <span
          className={`${LABEL} whitespace-nowrap text-[#E8DEC5]/55 md:tracking-[0.12em] lg:tracking-[0.2em]`}
        >
          {m.code}
        </span>
        <span
          className={`mt-3 font-sans text-base font-semibold uppercase tracking-[0.16em] transition-colors ${HOVER} lg:text-lg`}
          style={{ color: on ? BRASS : "#E8DEC5" }}
        >
          {m.name}
        </span>
        <span className="mt-1 font-sans text-base font-medium leading-snug text-[#E8DEC5]/85 lg:text-lg">
          {m.role}
        </span>
        <span className="mt-2 font-sans text-xs text-[#E8DEC5]/60">{m.scope.join(" · ")}</span>
      </>
    );
  };

  return (
    <section
      className="section-padding relative overflow-hidden text-[#E8DEC5]"
      style={{ background: CANVAS }}
    >
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-[0.04] mix-blend-screen"
        style={{ backgroundImage: PAPER_GRAIN }}
      />

      <div className="container-grove relative">
        <span className={`${LABEL} text-[#C5A059]`}>{section.eyebrow}</span>
        <h2 className="mt-4 text-4xl text-[#E8DEC5] sm:text-5xl">{section.headline}</h2>

        {/* The console. */}
        <div
          className="mt-12 border"
          style={{
            background: SURFACE,
            borderColor: "rgb(232 222 197 / 0.10)",
            boxShadow: "0 30px 80px rgba(0,0,0,.22), inset 0 1px rgba(255,255,255,.025)",
          }}
        >
          {/* Command layer. */}
          <div className="flex flex-col gap-6 px-6 pb-2 pt-8 sm:px-10 sm:pt-10 md:flex-row md:items-end md:justify-between">
            <div>
              <span className={`${LABEL} text-[#E8DEC5]/55`}>{hub.code}</span>
              <p className="mt-2 whitespace-nowrap font-heading text-[2.6rem] font-semibold uppercase leading-[0.95] text-[#E8DEC5] sm:text-7xl lg:text-8xl">
                {hub.wordmark}
              </p>
              <p className={`${LABEL} mt-3 text-[#E8DEC5]/55`}>{hub.sublabel}</p>
            </div>
            <ul className="flex flex-wrap gap-x-5 gap-y-1 md:flex-col md:items-end md:gap-1 md:pb-8">
              {hub.stance.map((line) => (
                <li
                  key={line}
                  className="whitespace-nowrap font-sans text-xs font-semibold uppercase tracking-[0.22em] text-[#E8DEC5]/80 md:text-sm"
                >
                  {line}
                </li>
              ))}
            </ul>
          </div>

          {/* Desktop and tablet: the full architecture. */}
          <div className="hidden px-10 md:block" onMouseLeave={clear}>
            <div aria-hidden="true" className="relative h-40">
              <Connectors segments={TOP} lit={lit} />
              <Nodes points={TOP_NODES} />
              <Pulse delay="0s" />
              {layers.map((layer, index) => {
                const x = index === 0 ? 10 : index === 1 ? 50 : 90;
                const y = index === 1 ? 45 : 58;
                return (
                  <span
                    key={layer.label}
                    className={`${LABEL} absolute -translate-x-1/2 -translate-y-1/2 px-2 py-1 transition-colors ${HOVER}`}
                    style={{
                      left: `${x}%`,
                      top: `${y}%`,
                      background: SURFACE,
                      color: layerLit(layer.modules) ? BRASS : "rgb(232 222 197 / 0.6)",
                    }}
                  >
                    {layer.label}
                  </span>
                );
              })}
              <span
                className={`${LABEL} absolute text-[#E8DEC5]/55`}
                style={{ left: "calc(50% + 12px)", top: "calc(22% - 1.4rem)" }}
              >
                {annotations.top}
              </span>
            </div>

            <ul className="grid grid-cols-5">
              {modules.map((m, i) => (
                <li key={m.code} className={`transition-opacity ${HOVER} ${moduleTone(i)}`}>
                  <button
                    type="button"
                    aria-describedby="architecture-route"
                    onMouseEnter={() => pick(i)}
                    onFocus={() => pick(i)}
                    onBlur={clear}
                    onClick={() => toggle(i)}
                    className={`flex w-full flex-col items-center px-2 py-6 text-center ${FOCUS_RING_ON_DARK}`}
                  >
                    {moduleBody(i)}
                  </button>
                </li>
              ))}
            </ul>

            <div aria-hidden="true" className="relative h-28">
              <Connectors segments={BOTTOM} lit={lit} />
              <Nodes points={BOTTOM_NODES} />
              <Pulse delay="10s" />
              <span
                className={`${LABEL} absolute text-[#E8DEC5]/55`}
                style={{ left: "calc(10% + 12px)", top: "calc(46% - 1.4rem)" }}
              >
                {annotations.rail}
              </span>
              <span
                className={`${LABEL} absolute text-[#E8DEC5]/55`}
                style={{ left: "calc(50% + 12px)", top: "66%" }}
              >
                {annotations.trunk}
              </span>
            </div>
          </div>

          {/* Phone: the same system as a vertical signal rail. */}
          <div className="px-6 pt-6 md:hidden">
            <ol className="relative border-l pl-6" style={{ borderColor: LINE }}>
              {layers.map((layer) => (
                <li key={layer.label} className="pb-2">
                  <span
                    className={`${LABEL} transition-colors ${HOVER}`}
                    style={{
                      color: layerLit(layer.modules) ? BRASS : "rgb(232 222 197 / 0.6)",
                    }}
                  >
                    {layer.label}
                  </span>
                  <ul className="mt-1">
                    {layer.modules.map((i) => (
                      <li
                        key={i}
                        className={`relative transition-opacity ${HOVER} ${moduleTone(i)}`}
                      >
                        <span
                          aria-hidden="true"
                          className={`absolute -left-[26px] top-9 h-[3px] w-[3px] transition-transform ${HOVER}`}
                          style={{
                            background: BRASS,
                            transform: lit.includes(i) ? "scale(2)" : "scale(1)",
                          }}
                        />
                        <button
                          type="button"
                          aria-describedby="architecture-route"
                          aria-pressed={active === i}
                          onClick={() => toggle(i)}
                          className={`flex w-full flex-col items-start py-4 text-left ${FOCUS_RING_ON_DARK}`}
                        >
                          {moduleBody(i)}
                        </button>
                      </li>
                    ))}
                  </ul>
                </li>
              ))}
            </ol>
          </div>

          {/* Campaign control and the live route. */}
          <div className="flex flex-col items-center px-6 pb-10 pt-6 text-center sm:px-10 md:pt-5">
            <span className={`${LABEL} text-[#E8DEC5]/55`}>{control.code}</span>
            <p className="mt-2 font-sans text-sm font-semibold uppercase tracking-[0.24em] text-[#E8DEC5]">
              {control.label}
            </p>
            <p className={`${LABEL} mt-2 flex items-center gap-2 text-[#E8DEC5]/60`}>
              <span aria-hidden="true" className="h-1 w-1" style={{ background: BRASS }} />
              {control.status}
            </p>
            <p className="mt-4 font-sans text-lg font-medium text-[#E8DEC5]/85">
              {control.outputs.join(" · ")}
            </p>
            <p
              id="architecture-route"
              aria-live="polite"
              className={`${LABEL} mt-6 min-h-[1rem] transition-colors ${HOVER}`}
              style={{ color: active === null ? "rgb(232 222 197 / 0.6)" : BRASS }}
            >
              {route.join(" → ")}
            </p>
          </div>
        </div>

        {/* The payoff. */}
        <div className="mt-16 max-w-5xl sm:mt-20">
          <p className="text-balance font-heading text-4xl font-semibold leading-[1.08] text-[#E8DEC5] sm:text-5xl lg:text-[4rem]">
            {emphasize(payoff.statement, payoff.emphasis)}
          </p>
          <p className={`${LABEL} mt-6 max-w-3xl leading-relaxed text-[#E8DEC5]/60`}>
            {payoff.proof}
          </p>
        </div>
      </div>
    </section>
  );
}
