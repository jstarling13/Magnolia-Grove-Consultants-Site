/**
 * Homepage sections that are built from reusable primitives
 * (OperationalSystemTabs, VendorCollapse). The business vertical will feed
 * the same components its own config.
 */

import type { OperationalSystemSection, VendorCollapseSection } from "@/types";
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

export const vendorCollapse: VendorCollapseSection = {
  eyebrow: "The Difference",
  headline: "One Team Instead of Five",
  figureLabel: "Fig. 01 / Single-point accountability",
  clientLabel: "Campaign",
  fragmented: {
    toggleLabel: "5 Separate Vendors",
    ownerLabel: "No single owner",
    ownerNote: "Accountable for the whole plan: no one",
    vendors: ["Field", "Digital", "Print", "Web", "PR"],
    scopes: [
      "Doors and walk lists",
      "Ads and video",
      "Mail and signs",
      "Site and donations",
      "Press and media",
    ],
    clientNote: "Five contacts. Five invoices.",
    caption:
      "Five vendors means five schedules, five reports and five invoices, and nobody is responsible for how it all fits together.",
    emphasis: ["nobody"],
  },
  unified: {
    toggleLabel: "One Magnolia Grove Team",
    hubLabel: "Magnolia Grove",
    ownerNote: "Accountable for the whole plan: us",
    capabilities: ["Field", "Digital", "Print", "Web", "Data"],
    scopes: [
      "Doors and walk lists",
      "Ads and video",
      "Mail and signs",
      "Site and donations",
      "Targeting and reports",
    ],
    notes: [
      "Field: door-knocking and walk lists, reported daily.",
      "Digital: ads and video aimed at the same voters.",
      "Print: mail and signs timed to the same calendar.",
      "Web: the site and donation page every piece points to.",
      "Data: one voter file and one report behind all of it.",
    ],
    clientNote: "One contact. One invoice.",
    caption: "You get one plan, and one person who answers for all of it.",
    emphasis: ["one plan", "one person"],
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
