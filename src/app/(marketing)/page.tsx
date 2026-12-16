import Hero from "@/components/Hero";
import EditorialProof from "@/components/home/EditorialProof";
import OperationalSystemTabs from "@/components/home/OperationalSystemTabs";
import VendorComparison from "@/components/VendorComparison";
import ResultsShowcase from "@/components/home/ResultsShowcase";
import Leadership from "@/components/home/Leadership";
import FinalCta from "@/components/home/FinalCta";
import { operationalSystem, resultsShowcase, vendorCollapse } from "@/config/homeConfig";
import { caseStudiesPage } from "@/config/pillarsConfig";

// Section rhythm, top to bottom: dark hero, quiet paper positioning, the
// pillar workflow on a drafting grid, the forest-green vendor collapse, the
// results readout, the founder, and a dark closing CTA. No two neighbors
// share a composition.
export default function Home() {
  return (
    <>
      <Hero />
      <EditorialProof />
      <OperationalSystemTabs section={operationalSystem} />
      <VendorComparison section={vendorCollapse} />
      <ResultsShowcase {...resultsShowcase} studies={caseStudiesPage.studies} />
      <Leadership />
      <FinalCta />
    </>
  );
}
