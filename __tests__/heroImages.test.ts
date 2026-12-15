import fs from "fs";
import path from "path";
import { describe, expect, it } from "vitest";
import { phoneHeroSrc } from "@/components/HeroImage";
import { bookingPage, caseStudiesPage, pillars, pillarsHub } from "@/config/pillarsConfig";
import { businessPillars, businessPillarsHub } from "@/config/businessPillarsConfig";

// HeroImage serves phones a pre-made <name>-828.webp copy. A missing copy would
// show phones a broken image, so every photo used as a page header needs one.
const heroSources = [
  "/images/hero-columns.webp", // homepage Hero
  bookingPage.heroImage,
  caseStudiesPage.heroImage,
  pillarsHub.heroImage,
  businessPillarsHub.heroImage,
  ...pillars.map((p) => p.image),
  ...businessPillars.map((p) => p.image),
];

describe("hero images", () => {
  it.each([...new Set(heroSources)])("%s has a phone-sized copy", (src) => {
    expect(src).toMatch(/\.webp$/);
    expect(fs.existsSync(path.join(process.cwd(), "public", phoneHeroSrc(src)))).toBe(true);
  });
});
