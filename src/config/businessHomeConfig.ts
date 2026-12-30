/**
 * Business homepage content for the shared homepage sections (Hero,
 * OperationalSystemTabs, CampaignArchitecture). Same components as the
 * political homepage, business wording. No invented metrics: the hero has no
 * stats row and there is no results section until Ben supplies real figures.
 */

import type { CampaignArchitectureSection, OperationalSystemSection } from "@/types";
import type { HeroContent } from "@/components/Hero";
import { businessPillars } from "@/config/businessPillarsConfig";
import { businessHero } from "@/config/businessConfig";
import { aboutClosingCta, teamSection, valuesSection } from "@/config/aboutConfig";

function deliverablesFor(slug: string, count = 4): string[] {
  const pillar = businessPillars.find((p) => p.slug === slug);
  return pillar ? pillar.deliverables.slice(0, count) : [];
}

export const businessHomeHero: HeroContent = {
  eyebrow: "Marketing & Growth / Columbus, GA",
  headline: businessHero.headline,
  subtitle: businessHero.subtitle,
  primaryCta: businessHero.primaryCta,
  primaryCtaHref: businessHero.primaryCtaHref,
  secondaryCta: "See Our Services",
  secondaryCtaHref: businessHero.secondaryCtaHref,
  proofPoints: businessHero.proofPoints,
};

export const businessOperationalSystem: OperationalSystemSection = {
  eyebrow: "What We Do",
  headline: "How each part of the work gets done",
  subtitle: "Pick a service to see the steps we follow and what you have in hand at the end.",
  systems: [
    {
      id: "outreach",
      code: "01",
      label: "Outreach",
      title: "Sales and outreach",
      summary:
        "We work out which prospects are worth contacting, plan the approach, send out an outreach team that we manage, and give you a report every day.",
      flow: ["Prospects", "Approach", "Outreach", "Daily Reporting", "Follow-Up"],
      deliverables: deliverablesFor("sales-outreach"),
      href: "/business/pillars/sales-outreach",
      linkLabel: "More on outreach",
    },
    {
      id: "digital",
      code: "02",
      label: "Digital",
      title: "Digital ads and video",
      summary:
        "We find your audience, produce the video and design, run ads where your customers are watching, and adjust quickly when things change.",
      flow: ["Audience", "Creative", "CTV / Social / Web", "Landing Page", "Customers"],
      deliverables: deliverablesFor("digital-marketing"),
      href: "/business/pillars/digital-marketing",
      linkLabel: "More on digital",
    },
    {
      id: "print",
      code: "03",
      label: "Print",
      title: "Mail and print",
      summary:
        "We design mail and materials personalized to each recipient, print them at volume, get them into the mail, and track when they arrive.",
      flow: ["List", "Variable Design", "Production", "Delivery", "Tracking"],
      deliverables: deliverablesFor("print-collateral"),
      href: "/business/pillars/print-collateral",
      linkLabel: "More on mail and print",
    },
    {
      id: "web",
      code: "04",
      label: "Web",
      title: "Websites and payments",
      summary:
        "We build a fast site that turns visitors into customers, connect it to your contact list and payments, and test everything before launch.",
      flow: ["Website", "Payments", "CRM", "SMS / Email", "Analytics"],
      deliverables: deliverablesFor("web-development"),
      href: "/business/pillars/web-development",
      linkLabel: "More on websites",
    },
  ],
};

export const businessArchitecture: CampaignArchitectureSection = {
  eyebrow: "The Difference",
  headline: "One Team Instead of Five",
  hub: {
    code: "MG / Command",
    wordmark: "Magnolia Grove",
    sublabel: "Growth command layer",
    stance: ["One team", "Accountable", "End to end"],
  },
  layers: [
    { label: "Strategy", modules: [0] },
    { label: "Execution", modules: [1, 2, 3] },
    { label: "Intelligence", modules: [4] },
  ],
  modules: [
    {
      code: "MG / Ops 01",
      name: "Outreach",
      role: "Prospecting",
      scope: ["Outreach", "Lists"],
      path: ["Outreach", "Program", "Reporting"],
      lights: [0],
    },
    {
      code: "MG / Digital 02",
      name: "Digital",
      role: "Demand",
      scope: ["Ads", "Video"],
      path: ["Digital", "Program", "Performance data"],
      lights: [1],
    },
    {
      code: "MG / Production 03",
      name: "Print",
      role: "Production",
      scope: ["Mail", "Signage"],
      path: ["Print", "Mail drop", "Program", "Reporting"],
      lights: [2],
    },
    {
      code: "MG / Infra 04",
      name: "Web",
      role: "Infrastructure",
      scope: ["Site", "Payments"],
      path: ["Web", "Payments", "Data", "Reporting"],
      lights: [3],
    },
    {
      code: "MG / Intel 05",
      name: "Reporting",
      role: "Intelligence",
      scope: ["Targeting", "Reporting"],
      path: ["Reporting", "Targeting", "Every channel"],
      lights: [4],
    },
  ],
  annotations: { top: "Coordinated", rail: "Measured", trunk: "Reported" },
  control: {
    code: "MG / Control",
    label: "Growth control",
    status: "Program active · 05 channels",
    outputs: ["Timeline", "Reporting", "Billing"],
    idlePath: ["All channels", "Growth control", "One report"],
  },
  payoff: {
    statement: "You get one plan, and one team that answers for all of it.",
    emphasis: ["one plan", "one team"],
    proof: "No handoffs between vendors. No five different reports. No five different invoices.",
  },
};

export const businessShopBand = {
  eyebrow: "Branded Products",
  headline: "Gear and giveaways with your logo on them.",
  body: "Shirts, drinkware, signs and promotional products for your team, your customers and your events, through our online store.",
  ctaLabel: "Visit the Shop",
  href: "https://magnoliagrove.espwebsites.com/",
};

export const businessFinalCta = {
  headline: "Let's talk about your growth.",
  body: "Tell us where things stand. We'll get on a call and tell you what it takes to move forward.",
};

/* Business About page: same sections as the political About page. The
 * political history timeline and client roster are campaign-specific, so the
 * business page leaves them out. */

export const businessValuesSection: typeof valuesSection = {
  ...valuesSection,
  items: valuesSection.items.map((item) =>
    item.title === "Strategic Clarity"
      ? {
          ...item,
          description:
            "Before a single ad is placed or a single call is made, we define a clear strategic path. Every action is deliberate and data-informed, in service of your goals.",
        }
      : item.title === "Relentless Execution"
        ? {
            ...item,
            description:
              "Execution is what separates a plan from a result. Our teams move fast, adapt on the fly, and deliver when it matters most.",
          }
        : item
  ),
};

export const businessTeamSection: typeof teamSection = {
  ...teamSection,
  members: teamSection.members.map((member) => ({
    ...member,
    bio: "Ben Garcia founded Magnolia Grove Consultants in 2024 to solve the vendor fragmentation he saw across marketing and outreach work: clients juggling a field team, an ad agency, a print shop and a web developer, with no one owning the whole picture. His focus is building operations that get real results. Under his leadership, the firm has grown into a trusted partner for organizations that want one team handling everything, done well.",
  })),
};

export const businessAboutClosingCta: typeof aboutClosingCta = {
  headline: "Ready to Get Started?",
  subtext:
    "Magnolia Grove provides the strategic and operational framework growing organizations rely on.",
  ctaLabel: "SCHEDULE A CONSULTATION",
  ctaHref: "/business/contact",
};
