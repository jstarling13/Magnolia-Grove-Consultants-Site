import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

let pathname = "/";
const replace = vi.fn();
const push = vi.fn();
vi.mock("next/navigation", () => ({
  usePathname: () => pathname,
  useRouter: () => ({ push, replace }),
}));

import VerticalGate from "@/components/VerticalGate";
import VerticalSwitch from "@/components/VerticalSwitch";

describe("VerticalGate", () => {
  beforeEach(() => {
    window.localStorage.clear();
    window.sessionStorage.clear();
    replace.mockClear();
    push.mockClear();
  });

  it("never redirects, even if the visitor picked business earlier in the visit", () => {
    window.sessionStorage.setItem("mg-vertical-choice", "business");
    pathname = "/";
    const { container } = render(<VerticalGate />);
    expect(replace).not.toHaveBeenCalled();
    expect(push).not.toHaveBeenCalled();
    expect(container.textContent).not.toContain("Which one are you?");
  });

  it("doesn't ask twice in the same visit", () => {
    window.sessionStorage.setItem("mg-vertical-choice", "political");
    pathname = "/";
    const { container } = render(<VerticalGate />);
    expect(container.textContent).not.toContain("Which one are you?");
  });

  it("asks again on a new visit and drops the old permanent choice", async () => {
    window.localStorage.setItem("mg-vertical-choice", "business");
    pathname = "/";
    render(<VerticalGate />);
    expect(await screen.findByRole("dialog")).toBeTruthy();
    expect(replace).not.toHaveBeenCalled();
    expect(window.localStorage.getItem("mg-vertical-choice")).toBeNull();
  });

  it("the header switch records the side the visitor moves to", () => {
    window.sessionStorage.setItem("mg-vertical-choice", "political");
    render(<VerticalSwitch to="business" />);
    fireEvent.click(screen.getByText(/For Businesses/));
    expect(window.sessionStorage.getItem("mg-vertical-choice")).toBe("business");
  });

  it("asks first-time visitors on the home page inside an accessible dialog", async () => {
    pathname = "/";
    render(<VerticalGate />);
    const dialog = await screen.findByRole("dialog");
    expect(dialog).toHaveAttribute("aria-modal", "true");
    expect(
      screen.getByRole("heading", { level: 2, name: /Welcome to Magnolia Grove/ })
    ).toBeTruthy();
    expect(screen.queryByRole("heading", { level: 1 })).toBeNull();
    const politicalBtn = screen.getByRole("button", { name: /Political Campaigns/ });
    expect(politicalBtn.className).toContain("focus-visible:outline-gold-bright");
  });

  it("can be closed with the close button and remembers the default choice", async () => {
    pathname = "/";
    render(<VerticalGate />);
    const closeBtn = await screen.findByRole("button", { name: /Close/i });
    fireEvent.click(closeBtn);
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(window.sessionStorage.getItem("mg-vertical-choice")).toBe("political");
  });

  it("never interrupts any non-homepage route", () => {
    const paths = [
      "/payment",
      "/login",
      "/privacy",
      "/terms",
      "/thank-you",
      "/booking",
      "/about",
      "/case-studies",
      "/merchandise",
      "/merchandise/nike-dri-fit-polo",
      "/merchandise/cart",
      "/orders/MG-00042",
    ];
    for (const path of paths) {
      pathname = path;
      const { container, unmount } = render(<VerticalGate />);
      expect(container.textContent).not.toContain("Which one are you?");
      unmount();
    }
  });
});
