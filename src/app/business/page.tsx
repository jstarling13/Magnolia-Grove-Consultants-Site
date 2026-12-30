import type { Metadata } from "next";
import { ArrowUpRight } from "lucide-react";
import Hero from "@/components/Hero";
import EditorialProof from "@/components/home/EditorialProof";
import OperationalSystemTabs from "@/components/home/OperationalSystemTabs";
import CampaignArchitecture from "@/components/home/CampaignArchitecture";
import Leadership from "@/components/home/Leadership";
import FinalCta from "@/components/home/FinalCta";
import Reveal from "@/components/Reveal";
import {
  businessAbout,
  businessHero,
  businessNav,
  businessTrustBadges,
  businessTrustBadgesLabel,
} from "@/config/businessConfig";
import {
  businessArchitecture,
  businessFinalCta,
  businessHomeHero,
  businessOperationalSystem,
  businessShopBand,
} from "@/config/businessHomeConfig";

export const metadata: Metadata = {
  title: "Marketing & Growth Execution | Magnolia Grove Consultants",
  description: businessHero.subtitle,
};

// Same section rhythm as the political homepage: dark hero, paper
// positioning, the service workflow, the one-team console, a store band in
// place of the results readout (no business results yet), Ben, dark CTA.
export default function BusinessHome() {
  return (
    <>
      <Hero content={businessHomeHero} />
      <EditorialProof
        about={businessAbout}
        trustBadges={businessTrustBadges}
        trustBadgesLabel={businessTrustBadgesLabel}
      />
      <OperationalSystemTabs section={businessOperationalSystem} />
      <CampaignArchitecture section={businessArchitecture} />

      <section className="border-y border-onyx/10 bg-cream-200 px-6 py-16 sm:px-8 lg:px-12">
        <Reveal className="container-grove flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <span className="eyebrow">{businessShopBand.eyebrow}</span>
            <h2 className="mt-3 text-3xl sm:text-4xl">{businessShopBand.headline}</h2>
            <p className="mt-4 text-base leading-relaxed text-onyx/75">{businessShopBand.body}</p>
          </div>
          <a
            href={businessShopBand.href}
            className="group inline-flex shrink-0 items-center justify-center gap-2 rounded-md bg-cta px-8 py-4 text-sm font-semibold text-cta-ink transition-colors hover:bg-cta-hover"
          >
            {businessShopBand.ctaLabel}
            <ArrowUpRight
              size={16}
              aria-hidden="true"
              className="transition-transform group-hover:-translate-y-0.5 group-hover:translate-x-0.5"
            />
          </a>
        </Reveal>
      </section>

      <Leadership aboutHref="/business/about" />
      <FinalCta
        headline={businessFinalCta.headline}
        body={businessFinalCta.body}
        ctaLabel={businessNav.primaryCta}
        ctaHref={businessNav.primaryCtaHref}
      />
    </>
  );
}
