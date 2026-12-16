import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import path from "node:path";
import Hero from "@/components/Hero";
import OperationalSystemTabs from "@/components/home/OperationalSystemTabs";
import ResultsShowcase from "@/components/home/ResultsShowcase";
import VendorComparison from "@/components/VendorComparison";
import { operationalSystem, resultsShowcase, vendorCollapse } from "@/config/homeConfig";
import { caseStudiesPage } from "@/config/pillarsConfig";

describe("Hero proof strip", () => {
  it("shows only verified figures and never the contradicted ones", () => {
    const { container } = render(<Hero />);
    const text = container.textContent ?? "";
    expect(text).toContain("Campaigns Served");
    expect(text).toContain("+7.4 PT");
    expect(text).not.toMatch(/Years Experience/i);
    expect(text).not.toMatch(/Execution Rate/i);
  });

  it("links the primary CTA to booking and the secondary to results", () => {
    render(<Hero />);
    expect(screen.getByRole("link", { name: /Request a Strategy Session/ })).toHaveAttribute(
      "href",
      "/booking"
    );
    expect(screen.getByRole("link", { name: /View Results/ })).toHaveAttribute(
      "href",
      "/case-studies"
    );
  });
});

describe("OperationalSystemTabs", () => {
  it("is a tablist with one tab per pillar and only the active panel shown", () => {
    render(<OperationalSystemTabs section={operationalSystem} />);
    const tabs = screen.getAllByRole("tab");
    expect(tabs).toHaveLength(4);
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");
    expect(tabs[0]).toHaveAttribute("tabindex", "0");
    expect(tabs[1]).toHaveAttribute("tabindex", "-1");
    // Hidden panels are excluded from the accessibility tree.
    expect(screen.getAllByRole("tabpanel")).toHaveLength(1);
  });

  it("moves selection and focus with the arrow keys, Home and End", () => {
    render(<OperationalSystemTabs section={operationalSystem} />);
    const tabs = screen.getAllByRole("tab");

    fireEvent.keyDown(tabs[0], { key: "ArrowRight" });
    expect(tabs[1]).toHaveAttribute("aria-selected", "true");
    expect(document.activeElement).toBe(tabs[1]);

    fireEvent.keyDown(tabs[1], { key: "End" });
    expect(tabs[3]).toHaveAttribute("aria-selected", "true");

    fireEvent.keyDown(tabs[3], { key: "ArrowRight" });
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");

    fireEvent.keyDown(tabs[0], { key: "ArrowLeft" });
    expect(tabs[3]).toHaveAttribute("aria-selected", "true");

    fireEvent.keyDown(tabs[3], { key: "Home" });
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");
  });

  it("shows the selected pillar's workflow and links to its pillar page", () => {
    render(<OperationalSystemTabs section={operationalSystem} />);
    fireEvent.click(screen.getAllByRole("tab")[2]);
    const panel = screen.getByRole("tabpanel");
    for (const step of ["Data", "Variable Design", "Production", "Delivery", "Tracking"]) {
      expect(within(panel).getByText(step)).toBeInTheDocument();
    }
    expect(within(panel).getByRole("link")).toHaveAttribute("href", "/pillars/print-media");
  });

  it("pulls real deliverables from each pillar", () => {
    for (const system of operationalSystem.systems) {
      expect(system.deliverables.length).toBeGreaterThan(0);
      expect(system.flow).toHaveLength(5);
    }
  });
});

describe("VendorComparison", () => {
  it("toggles between five vendors and one team, and says so in the caption", () => {
    render(<VendorComparison section={vendorCollapse} />);
    const fragmented = screen.getByRole("button", { name: "5 Separate Vendors" });
    const unified = screen.getByRole("button", { name: "One Magnolia Grove Team" });

    expect(fragmented).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByText("PR")).toBeInTheDocument();

    fireEvent.click(unified);
    expect(unified).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByText(vendorCollapse.unified.caption)).toBeInTheDocument();
    expect(screen.getByText("Data")).toBeInTheDocument();
    expect(screen.queryByText("PR")).not.toBeInTheDocument();
  });
});

describe("ResultsShowcase", () => {
  const props = { ...resultsShowcase, studies: caseStudiesPage.studies };

  it("lists the four verified results", () => {
    render(<ResultsShowcase {...props} />);
    const tabs = screen.getAllByRole("tab");
    expect(tabs.map((t) => t.textContent)).toEqual([
      expect.stringContaining("+7.4 PTS"),
      expect.stringContaining("3.2x ROI"),
      expect.stringContaining("89% Turnout"),
      expect.stringContaining("+5.1 PTS"),
    ]);
  });

  it("shows challenge, strategy, execution and result for the selected race", () => {
    render(<ResultsShowcase {...props} />);
    fireEvent.click(screen.getAllByRole("tab")[3]);
    const panel = screen.getByRole("tabpanel");
    const study = caseStudiesPage.studies[3];
    for (const text of [study.challenge, study.strategy, study.execution, study.result]) {
      expect(within(panel).getByText(text)).toBeInTheDocument();
    }
  });

  it("never prints a percentage share for a channel", () => {
    const { container } = render(<ResultsShowcase {...props} />);
    for (const panel of container.querySelectorAll('[role="tabpanel"]')) {
      const channelList = panel.querySelector("ul");
      expect(channelList?.textContent ?? "").not.toMatch(/\d+\s*%/);
    }
  });
});

describe("homepage copy rules", () => {
  it("uses no em dashes in the new homepage config", () => {
    const source = readFileSync(path.join(process.cwd(), "src/config/homeConfig.ts"), "utf8");
    expect(source).not.toContain("—");
  });
});
