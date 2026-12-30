import Link from "next/link";
import { ArrowRight } from "lucide-react";
import Reveal from "@/components/Reveal";

type Props = { headline?: string; body?: string; ctaLabel?: string; ctaHref?: string };

export default function FinalCta({
  headline = "Tell us about your race.",
  body = "Tell us where things stand and when the election is. We'll get on a call and tell you what we would do.",
  ctaLabel = "Request a Strategy Session",
  ctaHref = "/booking",
}: Props = {}) {
  return (
    <section className="texture-grid-dark border-t border-white/10 bg-onyx px-6 py-20 text-center sm:px-8 lg:px-12 lg:py-28">
      <Reveal className="mx-auto max-w-2xl">
        <h2 className="text-3xl text-white sm:text-4xl">{headline}</h2>
        <p className="mt-4 text-base leading-relaxed text-muted sm:text-lg">{body}</p>
        <Link
          href={ctaHref}
          className="group mt-8 inline-flex items-center gap-2 rounded-md bg-cta px-8 py-4 text-sm font-semibold uppercase tracking-wider text-cta-ink transition-all hover:bg-cta-hover"
        >
          {ctaLabel}
          <ArrowRight size={16} className="transition-transform group-hover:translate-x-1" />
        </Link>
      </Reveal>
    </section>
  );
}
