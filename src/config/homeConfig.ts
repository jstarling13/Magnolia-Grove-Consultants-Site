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
  eyebrow: "How the Work Moves",
  headline: "Four Pillars. One Operating System.",
  subtitle:
    "Every pillar runs on a defined flow, from the first target list to the last report. Pick one to see how the work moves through our team.",
  systems: [
    {
      id: "field",
      code: "01",
      label: "Field",
      title: "Field Execution & Ground Operations",
      summary:
        "We find the voters who decide the race, put a managed canvassing team on their doors, and report progress every day.",
      flow: ["Target", "Turf Build", "Canvass", "Daily Reporting", "Follow-Up"],
      deliverables: deliverablesFor("field-execution"),
      href: "/pillars/field-execution",
      linkLabel: "Explore Field Execution",
    },
    {
      id: "digital",
      code: "02",
      label: "Digital",
      title: "Digital Marketing & Media Strategy",
      summary:
        "We build the audience, produce the creative, and place it where those voters actually watch, then send them somewhere built to convert.",
      flow: ["Audience", "Creative", "CTV / Social / Web", "Landing Page", "Conversion"],
      deliverables: deliverablesFor("digital-marketing"),
      href: "/pillars/digital-marketing",
      linkLabel: "Explore Digital Marketing",
    },
    {
      id: "print",
      code: "03",
      label: "Print",
      title: "Print Media & Logistics",
      summary:
        "We turn voter data into personalized mail and materials, produce them at volume, and track them all the way to the mailbox.",
      flow: ["Data", "Variable Design", "Production", "Delivery", "Tracking"],
      deliverables: deliverablesFor("print-media"),
      href: "/pillars/print-media",
      linkLabel: "Explore Print & Logistics",
    },
    {
      id: "web",
      code: "04",
      label: "Web",
      title: "Web Development & Digital Automation",
      summary:
        "We build the campaign site and donation flow, connect them to one contact list, and automate the follow-up that keeps supporters engaged.",
      flow: ["Campaign Site", "Donation", "CRM", "SMS / Email", "Analytics"],
      deliverables: deliverablesFor("web-development"),
      href: "/pillars/web-development",
      linkLabel: "Explore Web & Automation",
    },
  ],
};

export const vendorCollapse: VendorCollapseSection = {
  eyebrow: "The Difference",
  headline: "One Team Instead of Five",
  clientLabel: "Campaign",
  fragmented: {
    toggleLabel: "5 Separate Vendors",
    vendors: ["Field", "Digital", "Print", "Web", "PR"],
    caption:
      "Five vendors. Five timelines, five reports, five invoices. Everyone pulls on the campaign, and nobody owns the whole picture.",
  },
  unified: {
    toggleLabel: "One Magnolia Grove Team",
    hubLabel: "Magnolia Grove",
    capabilities: ["Field", "Digital", "Print", "Web", "Data"],
    caption: "One Team. One Plan. One Point of Accountability.",
  },
};

export const resultsShowcase = {
  eyebrow: "Track Record",
  headline: "Real Races. Real Numbers.",
  subtitle:
    "Four competitive races, each with a verified result. Client names and districts are withheld to protect confidentiality.",
  linkLabel: "Read the Full Track Record",
  linkHref: "/case-studies",
  /** The channels every readout lists, in a fixed order. */
  channels: ["Field", "Direct Mail", "Digital", "Web"] as const,
};
