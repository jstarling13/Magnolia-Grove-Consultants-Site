/**
 * Homepage sections that are built from reusable primitives
 * (OperationalSystemTabs, VendorCollapse). The business vertical will feed
 * the same components its own config.
 */

import type { CampaignArchitectureSection, OperationalSystemSection } from "@/types";
import { pillars } from "@/config/pillarsConfig";

function deliverablesFor(slug: string, count = 4): string[] {
  const pillar = pillars.find((p) => p.slug === slug);
  return pillar ? pillar.deliverables.slice(0, count) : [];
}

export const operationalSystem: OperationalSystemSection = {
  eyebrow: "What We Do",
  headline: "How each part of the work gets done",
  subtitle: "Pick a service to see the steps we follow and what you have in hand at the end.",
  systems: [
    {
      id: "field",
      code: "01",
      label: "Field",
      title: "Field and canvassing",
      summary:
        "We work out which doors matter, build the walk lists, send out a canvassing team that we manage, and give you a report every day.",
      flow: ["Target", "Turf Build", "Canvass", "Daily Reporting", "Follow-Up"],
      deliverables: deliverablesFor("field-execution"),
      href: "/pillars/field-execution",
      linkLabel: "More on field work",
    },
    {
      id: "digital",
      code: "02",
      label: "Digital",
      title: "Digital ads and video",
      summary:
        "We decide who to reach, make the ads, run them on streaming TV, social and the web, and send people to a page where they can sign up or give.",
      flow: ["Audience", "Creative", "CTV / Social / Web", "Landing Page", "Conversion"],
      deliverables: deliverablesFor("digital-marketing"),
      href: "/pillars/digital-marketing",
      linkLabel: "More on digital",
    },
    {
      id: "print",
      code: "03",
      label: "Print",
      title: "Mail and print",
      summary:
        "We take your voter file, design mail that speaks to each household, print it, and track every piece until it lands.",
      flow: ["Data", "Variable Design", "Production", "Delivery", "Tracking"],
      deliverables: deliverablesFor("print-media"),
      href: "/pillars/print-media",
      linkLabel: "More on mail and print",
    },
    {
      id: "web",
      code: "04",
      label: "Web",
      title: "Websites and donations",
      summary:
        "We build your site and donation page, connect them to your contact list, and set up the texts and emails that go out after someone signs up or gives.",
      flow: ["Campaign Site", "Donation", "CRM", "SMS / Email", "Analytics"],
      deliverables: deliverablesFor("web-development"),
      href: "/pillars/web-development",
      linkLabel: "More on websites",
    },
  ],
};

export const campaignArchitecture: CampaignArchitectureSection = {
  eyebrow: "The Difference",
  headline: "One Team Instead of Five",
  hub: {
    code: "MG / Command",
    wordmark: "Magnolia Grove",
    sublabel: "Campaign command layer",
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
      name: "Field",
      role: "Voter contact",
      scope: ["Doors", "Walk lists"],
      path: ["Field", "Campaign", "Reporting"],
      lights: [0],
    },
    {
      code: "MG / Digital 02",
      name: "Digital",
      role: "Persuasion",
      scope: ["Ads", "Video"],
      path: ["Digital", "Campaign", "Performance data"],
      lights: [1],
    },
    {
      code: "MG / Production 03",
      name: "Print",
      role: "Production",
      scope: ["Mail", "Signs"],
      path: ["Print", "Mail drop", "Campaign", "Reporting"],
      lights: [2],
    },
    {
      code: "MG / Infra 04",
      name: "Web",
      role: "Infrastructure",
      scope: ["Site", "Donations"],
      path: ["Web", "Donations", "Data", "Reporting"],
      lights: [3, 4],
    },
    {
      code: "MG / Intel 05",
      name: "Data",
      role: "Intelligence",
      scope: ["Targeting", "Reporting"],
      path: ["Data", "Targeting", "Every channel"],
      lights: [4],
    },
  ],
  annotations: { top: "Coordinated", rail: "Measured", trunk: "Reported" },
  control: {
    code: "MG / Control",
    label: "Campaign control",
    status: "Campaign active · 05 channels",
    outputs: ["Timeline", "Reporting", "Billing"],
    idlePath: ["All channels", "Campaign control", "One report"],
  },
  payoff: {
    statement: "You get one plan, and one person who answers for all of it.",
    emphasis: ["one plan", "one person"],
    proof: "No handoffs between vendors. No five different reports. No five different invoices.",
  },
};

export const resultsShowcase = {
  eyebrow: "Track Record",
  headline: "Results from recent races",
  subtitle: "We don't name our clients or their districts, but every number here is real.",
  linkLabel: "See all results",
  linkHref: "/case-studies",
  /** The channels every readout lists, in a fixed order. */
  channels: ["Field", "Direct Mail", "Digital", "Web"] as const,
};
