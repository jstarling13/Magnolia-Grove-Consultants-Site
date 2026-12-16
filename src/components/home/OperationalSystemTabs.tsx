"use client";

import Link from "next/link";
import type { CSSProperties } from "react";
import { ArrowRight } from "lucide-react";
import type { OperationalSystemSection } from "@/types";
import { useRovingTabs } from "@/hooks/useRovingTabs";
import { FOCUS_RING, FOCUS_RING_ON_DARK } from "@/components/global/focusRing";

interface Props {
  section: OperationalSystemSection;
  /** Prefix for tab/panel ids, unique per page. */
  idBase?: string;
}

/**
 * The four pillars as an operating system: pick a pillar, see how the work
 * flows through the team, what you get, and where to read more.
 * Every panel is in the HTML (inactive ones `hidden`), so the content is
 * crawlable and works before hydration.
 */
export default function OperationalSystemTabs({ section, idBase = "ops" }: Props) {
  const { systems } = section;
  const { active, select, getTabProps, getPanelProps, tablistProps } = useRovingTabs(
    systems.length,
    idBase
  );

  return (
    <section className="section-padding texture-grid border-b border-onyx/10 bg-cream">
      <div className="container-grove">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-end">
          <div className="lg:col-span-7">
            <span className="eyebrow">{section.eyebrow}</span>
            <h2 className="mt-4 text-balance text-4xl leading-tight sm:text-5xl">
              {section.headline}
            </h2>
          </div>
          <p className="max-w-xl text-base leading-relaxed text-onyx/75 sm:text-lg lg:col-span-5">
            {section.subtitle}
          </p>
        </div>

        <div
          {...tablistProps}
          aria-label="Service pillars"
          className="mt-12 grid grid-cols-4 border border-onyx/20 bg-cream"
        >
          {systems.map((system, index) => {
            const selected = index === active;
            return (
              <button
                key={system.id}
                {...getTabProps(index)}
                className={`flex min-h-16 flex-col items-start justify-center gap-1 px-3 py-4 text-left transition-colors duration-200 sm:flex-row sm:items-center sm:gap-3 sm:px-6 ${
                  index > 0 ? "border-l border-onyx/20" : ""
                } ${selected ? "bg-onyx text-white" : "text-onyx hover:bg-cream-100"} ${
                  selected ? FOCUS_RING_ON_DARK : FOCUS_RING
                } focus-visible:relative focus-visible:z-10`}
              >
                <span
                  className={`font-sans text-xs font-semibold tabular-nums ${selected ? "text-gold-bright" : "text-gold-text"}`}
                >
                  {system.code}
                </span>
                <span className="font-sans text-xs font-bold uppercase tracking-[0.14em] sm:text-sm">
                  {system.label}
                </span>
              </button>
            );
          })}
        </div>

        {systems.map((system, index) => (
          <div
            key={system.id}
            {...getPanelProps(index)}
            className={`border-x border-b border-onyx/20 bg-cream ${FOCUS_RING}`}
          >
            {/* Display lives on this wrapper, not the panel: a display utility
                on the panel itself would override its `hidden` attribute. */}
            <div className="grid grid-cols-1 lg:grid-cols-12">
              <div className="p-6 sm:p-10 lg:col-span-5">
                <p className="caps-label text-gold-text">
                  Pillar {system.code} / {system.label}
                </p>
                <h3 className="mt-3 text-2xl leading-snug text-onyx sm:text-3xl">{system.title}</h3>
                <p className="mt-4 text-base leading-relaxed text-onyx/75">{system.summary}</p>

                <p className="caps-label mt-8 text-onyx/65">What You Get</p>
                <ul className="hairline-rows mt-3 border-y border-onyx/10">
                  {system.deliverables.map((item) => (
                    <li key={item} className="py-3 text-sm font-medium text-onyx">
                      {item}
                    </li>
                  ))}
                </ul>

                <Link
                  href={system.href}
                  className={`group mt-8 inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-gold-text transition-colors duration-200 hover:text-onyx ${FOCUS_RING}`}
                >
                  {system.linkLabel}
                  <ArrowRight
                    size={16}
                    aria-hidden="true"
                    className="transition-transform duration-200 group-hover:translate-x-1"
                  />
                </Link>
              </div>

              <div className="texture-grid-dark flex flex-col bg-onyx p-6 text-white sm:p-10 lg:col-span-7">
                <div className="flex items-center justify-between border-b border-white/15 pb-4">
                  <p className="caps-label text-gold-bright">Workflow / {system.label}</p>
                  <p className="caps-label text-white/65">{system.flow.length} Stages</p>
                </div>

                <ol
                  className="my-8 grid grid-cols-1 md:my-auto md:grid-cols-5 md:py-10"
                  aria-label={`${system.label} workflow`}
                >
                  {system.flow.map((step, stepIndex) => {
                    const last = stepIndex === system.flow.length - 1;
                    return (
                      <li
                        key={step}
                        className="step-in relative flex gap-4 pb-7 md:flex-col md:gap-4 md:pb-0 md:pr-3"
                        style={{ "--step": stepIndex } as CSSProperties}
                      >
                        {!last && (
                          <span
                            aria-hidden="true"
                            className="absolute left-[17px] top-9 h-[calc(100%-2.25rem)] w-px bg-white/30 md:left-9 md:top-[17px] md:h-px md:w-[calc(100%-2.25rem)]"
                          />
                        )}
                        <span
                          aria-hidden="true"
                          className={`relative z-10 flex h-9 w-9 shrink-0 items-center justify-center border font-sans text-xs font-semibold tabular-nums ${
                            last
                              ? "border-gold-bright bg-gold-bright text-onyx"
                              : "border-white/50 bg-onyx text-white"
                          }`}
                        >
                          {String(stepIndex + 1).padStart(2, "0")}
                        </span>
                        <span className="pt-2 font-heading text-base font-semibold uppercase leading-tight tracking-wide text-white md:pt-0 lg:text-lg">
                          {step}
                        </span>
                      </li>
                    );
                  })}
                </ol>

                <div className="mt-auto flex items-center justify-between gap-4 border-t border-white/15 pt-5">
                  <div className="flex items-center gap-3">
                    <div className="flex gap-1" aria-hidden="true">
                      {systems.map((other, otherIndex) => (
                        <span
                          key={other.id}
                          className={`h-1 w-6 ${otherIndex === index ? "bg-gold-bright" : "bg-white/25"}`}
                        />
                      ))}
                    </div>
                    <span className="caps-label text-white/65">
                      {index + 1} of {systems.length}
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => select(index + 1, true)}
                    className={`group inline-flex min-h-11 items-center gap-2 font-sans text-xs font-bold uppercase tracking-[0.14em] text-white transition-colors duration-200 hover:text-gold-bright ${FOCUS_RING_ON_DARK}`}
                  >
                    Next: {systems[(index + 1) % systems.length].label}
                    <ArrowRight
                      size={14}
                      aria-hidden="true"
                      className="transition-transform duration-200 group-hover:translate-x-1"
                    />
                  </button>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
