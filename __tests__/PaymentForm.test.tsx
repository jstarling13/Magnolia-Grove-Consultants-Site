import { render, screen, fireEvent } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import PaymentForm from "@/components/PaymentForm";

// Every client gets a custom package, so the form takes a plain amount and memo
// (the fixed-price package selector was removed in September 2026).
describe("PaymentForm amount", () => {
  it("has no package selector", () => {
    render(<PaymentForm />);
    expect(screen.queryByLabelText("What Are You Paying For?")).toBeNull();
  });

  it("takes a custom amount and memo as typed", () => {
    render(<PaymentForm />);
    const amount = screen.getByLabelText(/Amount/) as HTMLInputElement;
    const memo = screen.getByLabelText(/Memo/) as HTMLInputElement;

    fireEvent.change(amount, { target: { value: "1250" } });
    fireEvent.change(memo, { target: { value: "Invoice 1042" } });

    expect(amount.value).toBe("1250");
    expect(memo.value).toBe("Invoice 1042");
  });
});
