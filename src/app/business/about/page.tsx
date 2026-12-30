import type { Metadata } from "next";
import About from "@/components/About";
import CoreValues from "@/components/about/CoreValues";
import LeadershipTeam from "@/components/about/LeadershipTeam";
import AboutClosingCta from "@/components/about/AboutClosingCta";
import { businessAbout } from "@/config/businessConfig";
import {
  businessAboutClosingCta,
  businessTeamSection,
  businessValuesSection,
} from "@/config/businessHomeConfig";

export const metadata: Metadata = {
  title: "About | Magnolia Grove Consultants",
  description: businessAbout.body,
};

// Same sections as the political About page, minus the campaign history
// timeline and client roster, which are political-only.
export default function BusinessAboutPage() {
  return (
    <>
      <About about={businessAbout} headingLevel="h1" />
      <CoreValues valuesSection={businessValuesSection} />
      <LeadershipTeam teamSection={businessTeamSection} />
      <AboutClosingCta aboutClosingCta={businessAboutClosingCta} />
    </>
  );
}
