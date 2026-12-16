import Hero from "@/components/Hero";
import EditorialProof from "@/components/home/EditorialProof";
import OperationalSystemTabs from "@/components/home/OperationalSystemTabs";
import CampaignArchitecture from "@/components/home/CampaignArchitecture";
import ResultsShowcase from "@/components/home/ResultsShowcase";
import Leadership from "@/components/home/Leadership";
import FinalCta from "@/components/home/FinalCta";
import { campaignArchitecture, operationalSystem, resultsShowcase } from "@/config/homeConfig";
import { caseStudiesPage } from "@/config/pillarsConfig";

// Section rhythm, top to bottom: dark hero, quiet paper positioning, the
// pillar workflow on a drafting grid, the campaign-control console, the
// results readout, the founder, and a dark closing CTA. No two neighbors
// share a composition.
export default function Home() {
  return (
    <>
      <Hero />
      <EditorialProof />
      <OperationalSystemTabs section={operationalSystem} />
      <CampaignArchitecture section={campaignArchitecture} />
      <ResultsShowcase {...resultsShowcase} studies={caseStudiesPage.studies} />
      <Leadership />
      <FinalCta />
    </>
  );
}
