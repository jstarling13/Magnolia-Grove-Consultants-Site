/**
 * ============================================================================
 * MAGNOLIA GROVE CONSULTANTS — SITE CONFIG
 * ============================================================================
 * This is the single source of truth for every piece of copy, stat, link,
 * and label rendered on the site. Update the values below — no component
 * code needs to change.
 * ============================================================================
 */

import { Target, Megaphone, Printer, Globe, MapPin, Phone, Mail, Instagram } from "lucide-react";
import type {
  NavLink,
  ServicePillar,
  Metric,
  SocialLink,
  ContactDetail,
  FooterColumn,
} from "@/types";

/* ----------------------------------------------------------------------- */
/*  BRAND                                                                   */
/* ----------------------------------------------------------------------- */

export const brand = {
  name: "Magnolia Grove Consultants",
  shortName: "Magnolia Grove",
  tagline: "Political Campaign Consulting Built to Execute | Magnolia Grove",
  logoText: "Magnolia Grove",
  logoImage: "/images/logo-magnolia-grove-white.webp",
  logoImageAlt: "Magnolia Grove Consultants",
};

/* ----------------------------------------------------------------------- */
/*  PRIMARY NAVIGATION                                                     */
/* ----------------------------------------------------------------------- */

export const navLinks: NavLink[] = [
  { label: "Home", href: "/" },
  { label: "Services", href: "/pillars" },
  { label: "Results", href: "/case-studies" },
  { label: "About", href: "/about" },
  { label: "Shop", href: "https://magnoliagrove.espwebsites.com/" },
  { label: "Contact", href: "/booking" },
];

export const nav = {
  primaryCta: "Schedule Strategy Call",
  primaryCtaHref: "/booking",
};

/* ----------------------------------------------------------------------- */
/*  HERO SECTION                                                           */
/* ----------------------------------------------------------------------- */

export const hero = {
  eyebrow: "Campaign Consulting / Columbus, GA",
  headline: "One Team. Every Part of the Campaign.",
  subtitle:
    "We knock the doors, run the ads, print the mail and build the website, so you have one team to call instead of five.",
  primaryCta: "Request a Strategy Session",
  primaryCtaHref: "/booking",
  secondaryCta: "View Results",
  secondaryCtaHref: "/case-studies",
  proofPoints: ["Field", "Digital", "Print", "Web"],
  // Only figures that hold up next to the About page. Deliberately left out:
  // "14+ Years Experience" (the firm was founded in 2024) and "100% Execution
  // Rate" (not a measurable claim).
  // TODO [NEEDS OWNER]: Ben to confirm what "14+ years" counts (e.g. combined
  // team experience) before it is shown anywhere.
  proofStrip: [
    { value: "15", label: "Campaigns" },
    { value: "$500K+", label: "Raised for Clients" },
    { value: "15M", label: "Views in 2026" },
    { value: "+32 PT", label: "Best 2026 Margin" },
  ],
  // Optional photo for the right side of the hero on desktop. Left empty on
  // purpose: real campaign or print-shop photography goes here, not stock.
  // Supply a .webp plus a "-828.webp" phone copy (see components/HeroImage).
  photo: null as { src: string; alt: string } | null,
};

/* ----------------------------------------------------------------------- */
/*  CORE SERVICES — 4 PILLARS                                              */
/* ----------------------------------------------------------------------- */

export const servicesIntro = {
  eyebrow: "What We Do",
  headline: "Four Pillars. One Team.",
  subtitle: "Field, digital, print, and web, run by one team instead of five vendors.",
};

export const servicePillars: ServicePillar[] = [
  {
    id: "strategy-sales",
    icon: Target,
    title: "Strategy & Sales",
    description:
      "We identify the right voters, manage a canvassing team to knock on doors, and track progress every day.",
    subItems: [
      "Targeted Door-Knocking Routes",
      "Proven Conversation Scripts",
      "Daily Progress Reports",
    ],
    image: "/images/pillar-1-field-ops.webp",
    imageAlt: "Tactical district map with compass, voter density and turf status legend",
    pillarSlug: "field-execution",
  },
  {
    id: "digital-marketing",
    icon: Megaphone,
    title: "Digital Marketing",
    description:
      "We place ads where your audience is actually watching, produce professional video, and respond fast when the conversation shifts.",
    subItems: [
      "Streaming & TV Ads",
      "Fast-Turnaround Messaging",
      "Pages Built to Turn Visitors into Donors",
    ],
    image: "/images/pillar-2-media.webp",
    imageAlt: "Cinema camera lens with live data and analytics overlay",
    pillarSlug: "digital-marketing",
  },
  {
    id: "printing-media",
    icon: Printer,
    title: "Printing & Media Collateral",
    description:
      "We design and print mailers, yard signs, and campaign materials, personalized where it counts and delivered on time.",
    subItems: ["Personalized Direct Mail", "Trackable QR Codes", "Yard Signs & Banners"],
    image: "/images/pillar-3-print.webp",
    imageAlt: "Offset printing press running a paper feed",
    pillarSlug: "print-media",
  },
  {
    id: "web-development",
    icon: Globe,
    title: "Web Development & Digital",
    description:
      "We build fast, mobile-friendly websites with secure donation pages, and connect everything to your contact list automatically.",
    subItems: [
      "Fast-Loading Pages",
      "Secure Online Donations",
      "Automatic Text & Email Follow-Ups",
    ],
    image: "/images/pillar-4-web.webp",
    imageAlt: "Laptop displaying campaign strategy code and a donor network dashboard",
    pillarSlug: "web-development",
  },
];

/* ----------------------------------------------------------------------- */
/*  TRUST BADGES                                                           */
/* ----------------------------------------------------------------------- */

export const trustBadgesLabel = "Who We Work With";

export const trustBadges = [
  { id: "campaigns", label: "Candidates" },
  { id: "pacs", label: "PACs" },
  { id: "nonprofits", label: "Advocacy groups and nonprofits" },
  { id: "enterprise", label: "Businesses" },
];

/* ----------------------------------------------------------------------- */
/*  METRICS / SOCIAL PROOF                                                 */
/* ----------------------------------------------------------------------- */

// TODO [NEEDS OWNER]: "14+ Years Experience" and "100% Execution Rate" were
// removed. The first conflicts with the 2024 founding date on /about, the
// second is not measurable. Re-add only with Ben's confirmed wording.
export const metrics: Metric[] = [
  { id: "campaigns", value: 15, suffix: "", prefix: "", label: "Campaigns Served" },
  { id: "raised", value: 500, suffix: "K+", prefix: "$", label: "Raised for Clients" },
  { id: "views", value: 15, suffix: "M", prefix: "", label: "Views for Clients, 2026 Cycle" },
];

/* ----------------------------------------------------------------------- */
/*  ABOUT / WHY US                                                         */
/* ----------------------------------------------------------------------- */

export const about = {
  eyebrow: "Why Magnolia Grove",
  headline: "The same people handle your field, mail, ads and website.",
  body: "Most campaigns end up hiring a canvassing firm, an ad agency, a print shop and a web developer, then spend the last month of the race getting them to talk to each other. Ben Garcia started Magnolia Grove in 2024 so a campaign could hire one team for all of it.",
  bullets: [
    "One person to call: Ben is your contact for field, mail, digital and the website. You never have to relay messages between vendors.",
    "Money spent where it moves votes: We aim your budget at the voters who can still be persuaded or turned out.",
    "Quick turnaround: When the news turns against you, we help you answer in hours.",
  ],
};

/* ----------------------------------------------------------------------- */
/*  LEAD CAPTURE FORM                                                      */
/* ----------------------------------------------------------------------- */

export const leadForm = {
  eyebrow: "Get Started",
  headline: "Schedule a Private Strategy Session",
  subtitle:
    "Connect directly with our senior advisors to talk through your goals, timeline, and budget.",
  serviceOptions: servicePillars.map((pillar) => pillar.title),
  messagePlaceholder: "Briefly tell us about your campaign, race, or project...",
  submitLabel: "Submit Request",
  submittingLabel: "Submitting...",
  successTitle: "Request Received",
  successMessage:
    "Request received. A senior advisor will reach out within 12 hours. Everything you share stays confidential.",
  errorMessage:
    "Something went wrong. Please double-check your contact information or reach out directly via ben@magnoliagrovega.com.",
  privacyNote: "Everything you share with us is kept strictly confidential.",
};

/* ----------------------------------------------------------------------- */
/*  CONTACT DETAILS                                                        */
/* ----------------------------------------------------------------------- */

export const contactDetails: ContactDetail[] = [
  {
    icon: MapPin,
    label: "Address",
    value: "Columbus, GA",
  },
  {
    icon: Phone,
    label: "Phone",
    value: "(706) 573-1719",
    href: "tel:+17065731719",
  },
  {
    icon: Mail,
    label: "Email",
    value: "ben@magnoliagrovega.com",
    href: "mailto:ben@magnoliagrovega.com",
  },
];

/* ----------------------------------------------------------------------- */
/*  FOOTER                                                                  */
/* ----------------------------------------------------------------------- */

export const footer = {
  description:
    "Magnolia Grove Consultants provides field, digital, print, and web strategy for political campaigns and PACs, with capacity for advocacy organizations and enterprise clients.",
  legalDisclaimer: "Magnolia Grove Consultants, LLC. All rights reserved.",
  columns: [
    {
      title: "Company",
      links: [
        { label: "About", href: "/about" },
        { label: "Results", href: "/case-studies" },
        { label: "Shop", href: "https://magnoliagrove.espwebsites.com/" },
        { label: "Contact", href: "/booking" },
        { label: "Pay an Invoice", href: "/payment" },
        { label: "Log In", href: "/login" },
      ],
    },
  ] as FooterColumn[],
  copyrightName: brand.name,
};

export const socialLinks: SocialLink[] = [
  {
    id: "instagram",
    label: "Instagram",
    href: "https://www.instagram.com/magnoliagrovega",
    icon: Instagram,
  },
];
