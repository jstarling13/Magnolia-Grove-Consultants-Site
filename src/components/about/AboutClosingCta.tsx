import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { aboutClosingCta as politicalCta } from "@/config/aboutConfig";
import Reveal from "@/components/Reveal";

export default function AboutClosingCta({
  aboutClosingCta = politicalCta,
}: { aboutClosingCta?: typeof politicalCta } = {}) {
  return (
    <section className="border-t border-line bg-onyx px-6 py-20 text-center sm:px-8 lg:px-12 lg:py-28">
      <Reveal className="mx-auto max-w-2xl">
        <h2 className="text-3xl text-white sm:text-4xl">{aboutClosingCta.headline}</h2>
        <p className="mt-4 text-base leading-relaxed text-muted sm:text-lg">
          {aboutClosingCta.subtext}
        </p>
        <Link
          href={aboutClosingCta.ctaHref}
          className="group mt-8 inline-flex items-center gap-2 rounded-md bg-cta px-8 py-4 text-sm font-semibold uppercase tracking-wider text-cta-ink transition-all hover:bg-cta-hover"
        >
          {aboutClosingCta.ctaLabel}
          <ArrowRight size={16} className="transition-transform group-hover:translate-x-1" />
        </Link>
      </Reveal>
    </section>
  );
}
