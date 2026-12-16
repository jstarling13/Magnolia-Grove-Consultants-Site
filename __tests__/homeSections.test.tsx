import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import path from "node:path";
import Hero from "@/components/Hero";
import OperationalSystemTabs from "@/components/home/OperationalSystemTabs";
import ResultsShowcase from "@/components/home/ResultsShowcase";
import CampaignArchitecture from "@/components/home/CampaignArchitecture";
import { campaignArchitecture, operationalSystem, resultsShowcase } from "@/config/homeConfig";
import { caseStudiesPage } from "@/config/pillarsConfig";

describe("Hero proof strip", () => {
  it("shows only verified figures and never the contradicted ones", () => {
    const { container } = render(<Hero />);
    const text = container.textContent ?? "";
    expect(text).toContain("Campaigns");
    expect(text).toContain("+32 PT");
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

describe("CampaignArchitecture", () => {
  const route = () => document.getElementById("architecture-route")?.textContent;

  it("shows the five modules and starts quiet on the idle route", () => {
    render(<CampaignArchitecture section={campaignArchitecture} />);
    for (const m of campaignArchitecture.modules) {
      expect(screen.getAllByText(m.name).length).toBeGreaterThan(0);
    }
    expect(route()).toBe(campaignArchitecture.control.idlePath.join(" → "));
  });

  it("prints a module's route when it is hovered, and resets on leave", () => {
    render(<CampaignArchitecture section={campaignArchitecture} />);
    const web = screen.getAllByRole("button", { name: /MG \/ Infra 04/ })[0];
    fireEvent.mouseEnter(web);
    expect(route()).toBe("Web → Donations → Data → Reporting");
    fireEvent.blur(web);
    expect(route()).toBe(campaignArchitecture.control.idlePath.join(" → "));
  });

  it("every module lights itself, and only real modules", () => {
    campaignArchitecture.modules.forEach((m, i) => {
      expect(m.lights).toContain(i);
      m.lights.forEach((n) => expect(n).toBeLessThan(campaignArchitecture.modules.length));
    });
  });

  it("ends on the payoff and the proof line", () => {
    const { container } = render(<CampaignArchitecture section={campaignArchitecture} />);
    expect(container.textContent).toContain(campaignArchitecture.payoff.statement);
    expect(container.textContent).toContain(campaignArchitecture.payoff.proof);
  });
});

describe("ResultsShowcase", () => {
  const props = { ...resultsShowcase, studies: caseStudiesPage.studies };

  it("lists the three real 2026 races", () => {
    render(<ResultsShowcase {...props} />);
    const tabs = screen.getAllByRole("tab");
    expect(tabs.map((t) => t.textContent)).toEqual([
      expect.stringContaining("+32.2 PTS"),
      expect.stringContaining("+15.5 PTS"),
      expect.stringContaining("+23.2 PTS"),
    ]);
  });

  it("is honest that the mayoral runoff was lost", () => {
    render(<ResultsShowcase {...props} />);
    fireEvent.click(screen.getAllByRole("tab")[2]);
    const panel = screen.getByRole("tabpanel");
    expect(within(panel).getByText("Lost by 997 votes")).toBeInTheDocument();
  });

  it("shows only the stages that have been written, never empty ones", () => {
    render(<ResultsShowcase {...props} />);
    const panel = screen.getByRole("tabpanel");
    const study = caseStudiesPage.studies[0];
    expect(within(panel).getByText(study.challenge)).toBeInTheDocument();
    expect(within(panel).getByText(study.result)).toBeInTheDocument();
    if (!study.strategy) expect(within(panel).queryByText(/The Plan/)).not.toBeInTheDocument();
  });

  it("never shows channel bars it was not given, and never a percentage share", () => {
    const { container } = render(<ResultsShowcase {...props} />);
    caseStudiesPage.studies.forEach((study, index) => {
      const panel = container.querySelector(`#results-panel-${index}`)!;
      const channels = panel.querySelector("[data-channels]");
      if (!study.channels?.length) expect(channels).toBeNull();
      else expect(channels?.textContent ?? "").not.toMatch(/\d+\s*%/);
    });
  });

  it("never names a candidate", () => {
    const text = JSON.stringify(caseStudiesPage.studies).toLowerCase();
    for (const name of ["cogle", "hugley", "brass", "robertson"]) {
      expect(text).not.toContain(name);
    }
  });
});

describe("homepage copy rules", () => {
  it("uses no em dashes in the new homepage config", () => {
    const source = readFileSync(path.join(process.cwd(), "src/config/homeConfig.ts"), "utf8");
    expect(source).not.toContain("—");
  });
});
