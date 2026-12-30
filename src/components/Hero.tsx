import Link from "next/link";
import { ArrowRight } from "lucide-react";
import HeroImage from "@/components/HeroImage";
import { hero as politicalHero } from "@/config/siteConfig";

export type HeroContent = Omit<typeof politicalHero, "proofStrip" | "photo"> & {
  proofStrip?: { value: string; label: string }[];
  photo?: { src: string; alt: string } | null;
};

/**
 * Editorial hero. Type carries the page, so the largest paint is the
 * headline (fast LCP) rather than a stock photo under a heavy overlay.
 * When real campaign or print-shop photography exists, set `hero.photo` in
 * siteConfig and it renders on the right at full strength on desktop.
 */
export default function Hero({ content }: { content?: HeroContent } = {}) {
  const hero: HeroContent = content ?? politicalHero;
  const photo = hero.photo ?? null;
  const stats = hero.proofStrip ?? [];

  return (
    <section id="top" className="texture-grid-dark relative overflow-hidden bg-onyx">
      {photo && (
        <div className="absolute inset-y-0 right-0 hidden w-[42%] lg:block" aria-hidden="true">
          <HeroImage src={photo.src} alt="" priority />
          <div className="absolute inset-0 bg-gradient-to-r from-onyx via-onyx/30 to-transparent" />
        </div>
      )}

      <div className="container-grove relative px-6 pb-14 pt-16 sm:px-8 sm:pb-16 sm:pt-20 lg:px-12 lg:pb-20 lg:pt-28">
        <div className="max-w-4xl">
          <p className="caps-label text-gold-bright">{hero.eyebrow}</p>

          <h1 className="mt-6 text-balance text-5xl leading-[1.04] text-white sm:text-6xl lg:text-7xl xl:text-[5.5rem]">
            {hero.headline}
          </h1>

          <p className="mt-6 font-sans text-sm font-semibold uppercase tracking-[0.2em] text-white sm:text-base">
            {hero.proofPoints.map((point, index) => (
              <span key={point}>
                {index > 0 && (
                  <span className="px-2 text-gold-bright sm:px-3" aria-hidden="true">
                    /
                  </span>
                )}
                {point}
              </span>
            ))}
          </p>

          <p className="mt-6 max-w-2xl text-lg leading-relaxed text-white/75 sm:text-xl">
            {hero.subtitle}
          </p>

          <div className="mt-10 flex flex-col items-start gap-6 sm:flex-row sm:items-center sm:gap-8">
            <Link
              href={hero.primaryCtaHref}
              className="group inline-flex w-full items-center justify-center gap-2 rounded-md bg-cta px-8 py-4 text-sm font-semibold text-cta-ink transition-colors duration-200 hover:bg-cta-hover sm:w-auto"
            >
              {hero.primaryCta}
              <ArrowRight
                size={18}
                aria-hidden="true"
                className="transition-transform duration-200 group-hover:translate-x-1"
              />
            </Link>
            <Link
              href={hero.secondaryCtaHref}
              className="group inline-flex min-h-11 items-center gap-2 text-sm font-semibold text-white underline decoration-white/30 underline-offset-[6px] transition-colors duration-200 hover:text-gold-bright hover:decoration-gold-bright"
            >
              {hero.secondaryCta}
              <ArrowRight
                size={16}
                aria-hidden="true"
                className="transition-transform duration-200 group-hover:translate-x-1"
              />
            </Link>
          </div>
        </div>

        {stats.length > 0 && (
          <dl className="mt-14 grid grid-cols-2 gap-x-6 gap-y-8 border-t border-white/15 pt-8 lg:mt-20 lg:grid-cols-4">
            {stats.map((item, index) => (
              <div
                key={item.label}
                className={`flex flex-col-reverse gap-2 ${index > 0 ? "lg:border-l lg:border-white/15 lg:pl-6" : ""}`}
              >
                <dt className="caps-label text-white/65">{item.label}</dt>
                <dd className="font-heading text-4xl font-semibold tabular-nums text-white sm:text-5xl">
                  {item.value}
                </dd>
              </div>
            ))}
          </dl>
        )}
      </div>
    </section>
  );
}
