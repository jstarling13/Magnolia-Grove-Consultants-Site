"use client";

import Link from "next/link";
import { ArrowRight } from "lucide-react";
import type { CaseStudy, CaseStudyChannel } from "@/types";
import { useRovingTabs } from "@/hooks/useRovingTabs";
import { FOCUS_RING } from "@/components/global/focusRing";

interface Props {
  eyebrow: string;
  headline: string;
  subtitle: string;
  linkLabel: string;
  linkHref: string;
  channels: readonly CaseStudyChannel[];
  studies: CaseStudy[];
}

const ROLE_WIDTH = { Lead: "100%", Support: "45%" } as const;

/** The race as a story. Stages Ben hasn't described yet are left out. */
function StageList({ study }: { study: CaseStudy }) {
  const stages = [
    { label: "The Problem", text: study.challenge },
    { label: "The Plan", text: study.strategy },
    { label: "What We Did", text: study.execution },
    { label: "What Happened", text: study.result },
  ].filter((stage): stage is { label: string; text: string } => Boolean(stage.text));

  const cols =
    stages.length >= 4
      ? "sm:grid-cols-2 xl:grid-cols-4"
      : stages.length === 3
        ? "sm:grid-cols-3"
        : "sm:grid-cols-2";

  return (
    <ol className={`grid grid-cols-1 gap-px border-t border-onyx/15 bg-onyx/15 ${cols}`}>
      {stages.map((stage, stageIndex) => (
        <li key={stage.label} className="bg-cream-100 px-6 py-6 sm:px-8">
          <p className="caps-label text-gold-text">
            {caseNumber(stageIndex)} {stage.label}
          </p>
          <p className="mt-3 text-sm leading-relaxed text-onyx/80">{stage.text}</p>
        </li>
      ))}
    </ol>
  );
}

function caseNumber(index: number) {
  return String(index + 1).padStart(2, "0");
}

/**
 * Results as an editorial data readout: pick a race, read its figure, the
 * channels it ran on, and how it moved from challenge to result.
 * Channel bars show each channel's role (lead or support), never a share of
 * spend: we do not have verified per-channel splits, so we do not draw them.
 */
export default function ResultsShowcase(props: Props) {
  const { studies, channels } = props;
  const { active, getTabProps, getPanelProps, tablistProps } = useRovingTabs(
    studies.length,
    "results",
    "both"
  );

  return (
    <section className="section-padding border-b border-onyx/10 bg-cream">
      <div className="container-grove">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-end">
          <div className="lg:col-span-7">
            <span className="eyebrow">{props.eyebrow}</span>
            <h2 className="mt-4 text-4xl sm:text-5xl">{props.headline}</h2>
          </div>
          <p className="max-w-xl text-base leading-relaxed text-onyx/75 sm:text-lg lg:col-span-5">
            {props.subtitle}
          </p>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-6 lg:grid-cols-12 lg:gap-8">
          <div
            {...tablistProps}
            aria-label="Results"
            className="grid grid-cols-2 gap-px self-start border border-onyx/20 bg-onyx/20 lg:col-span-4 lg:grid-cols-1"
          >
            {studies.map((study, index) => {
              const selected = index === active;
              return (
                <button
                  key={study.id}
                  {...getTabProps(index)}
                  className={`flex flex-col items-start gap-2 px-4 py-4 text-left transition-colors duration-200 sm:px-5 lg:py-5 ${
                    selected ? "bg-onyx text-white" : "bg-cream text-onyx hover:bg-cream-100"
                  } ${FOCUS_RING} focus-visible:relative focus-visible:z-10`}
                >
                  <span
                    className={`caps-label ${selected ? "text-gold-bright" : "text-gold-text"}`}
                  >
                    Result {caseNumber(index)} / {study.shortLabel}
                  </span>
                  <span className="font-heading text-2xl font-semibold tabular-nums sm:text-3xl">
                    {study.metric}
                  </span>
                </button>
              );
            })}
          </div>

          <div className="lg:col-span-8">
            {studies.map((study, index) => (
              <article
                key={study.id}
                {...getPanelProps(index)}
                className={`border border-onyx/20 bg-cream-100 ${FOCUS_RING}`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-onyx/15 px-6 py-3 sm:px-8">
                  <p className="caps-label text-onyx">
                    Result {caseNumber(index)} / {study.shortLabel}
                  </p>
                  <p className="caps-label text-onyx/65">Client Confidential</p>
                </div>

                <div className="grid grid-cols-1 gap-8 px-6 py-8 sm:px-8 md:grid-cols-2">
                  <div>
                    <p className="font-heading text-7xl font-semibold tabular-nums leading-none text-onyx sm:text-8xl">
                      {study.metric}
                    </p>
                    <p className="caps-label mt-3 text-gold-text">{study.metricLabel}</p>
                    <h3 className="mt-6 text-xl leading-snug text-onyx sm:text-2xl">
                      {study.district}
                    </h3>
                  </div>

                  <div>
                    <p className="caps-label text-onyx/65">The Numbers</p>
                    <dl className="hairline-rows mt-3 border-y border-onyx/15">
                      {study.facts.map((fact) => (
                        <div
                          key={fact.label}
                          className="flex items-baseline justify-between gap-4 py-3"
                        >
                          <dt className="text-sm text-onyx/75">{fact.label}</dt>
                          <dd className="text-right text-base font-semibold tabular-nums text-onyx">
                            {fact.value}
                          </dd>
                        </div>
                      ))}
                    </dl>

                    {study.channels && study.channels.length > 0 && (
                      <div className="mt-8" data-channels>
                        <p className="caps-label text-onyx/65">Channels Used</p>
                        <ul className="mt-4 flex flex-col gap-4">
                          {channels.map((channel) => {
                            const use = study.channels?.find((c) => c.channel === channel);
                            return (
                              <li
                                key={channel}
                                className="grid grid-cols-[6.5rem_1fr_4.5rem] items-center gap-3"
                              >
                                <span className="text-sm font-medium text-onyx">{channel}</span>
                                <span className="h-2 bg-onyx/10" aria-hidden="true">
                                  {use && (
                                    <span
                                      className={`bar-grow block h-full ${use.role === "Lead" ? "bg-onyx" : "bg-gold-text"}`}
                                      style={{ width: ROLE_WIDTH[use.role] }}
                                    />
                                  )}
                                </span>
                                <span
                                  className={`text-right font-sans text-[0.7rem] font-medium uppercase tracking-[0.1em] ${
                                    use ? "text-onyx" : "text-onyx/65"
                                  }`}
                                >
                                  {use ? use.role : "Not Used"}
                                </span>
                              </li>
                            );
                          })}
                        </ul>
                        <p className="mt-4 text-xs leading-relaxed text-onyx/65">
                          Bars show which channel led and which backed it up. They are not shares of
                          spending.
                        </p>
                      </div>
                    )}
                  </div>
                </div>

                <StageList study={study} />

                <div className="border-t border-onyx/15 px-6 py-4 sm:px-8">
                  <Link
                    href={`${props.linkHref}#${study.id}`}
                    className={`group inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-gold-text transition-colors duration-200 hover:text-onyx ${FOCUS_RING}`}
                  >
                    Read the full case
                    <ArrowRight
                      size={16}
                      aria-hidden="true"
                      className="transition-transform duration-200 group-hover:translate-x-1"
                    />
                  </Link>
                </div>
              </article>
            ))}

            <Link
              href={props.linkHref}
              className={`group mt-6 inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-onyx underline decoration-onyx/30 underline-offset-[6px] transition-colors duration-200 hover:text-gold-text ${FOCUS_RING}`}
            >
              {props.linkLabel}
              <ArrowRight
                size={16}
                aria-hidden="true"
                className="transition-transform duration-200 group-hover:translate-x-1"
              />
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}
