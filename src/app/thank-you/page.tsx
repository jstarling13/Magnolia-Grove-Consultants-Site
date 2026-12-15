import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";
import { CheckCircle2, CalendarClock, ArrowRight } from "lucide-react";
import { leadForm } from "@/config/siteConfig";
import { bookingPage } from "@/config/pillarsConfig";
import CreateAccountPrompt from "@/components/CreateAccountPrompt";
import MerchPurchaseTracker from "@/components/merchandise/MerchPurchaseTracker";

export const metadata: Metadata = {
  title: "Thank You | Magnolia Grove Consultants",
  robots: { index: false, follow: true },
};

interface ThankYouPageProps {
  // `email` is no longer used: old links (and bookmarks) that still carry it are redirected away.
  searchParams: Promise<{ source?: string; email?: string }>;
}

const copyBySource = {
  lead: {
    eyebrow: leadForm.successTitle,
    headline: "Your Message Is in the War Room.",
    message: leadForm.successMessage,
  },
  strategy: {
    eyebrow: bookingPage.successTitle,
    headline: "Your Strategy Session Is Locked In.",
    message: bookingPage.successMessage,
  },
  merch: {
    eyebrow: "Payment Received",
    headline: "Thank You — We're Placing Your Order.",
    message:
      "Your payment cleared. We're placing your merchandise order now. You'll get a receipt by email, and we'll email tracking details as soon as your order ships.",
  },
  default: {
    eyebrow: "Submission Received",
    headline: "Thank You.",
    message: "Your submission has been received. Our team will follow up shortly.",
  },
} as const;

export default async function ThankYouPage({ searchParams }: ThankYouPageProps) {
  const { source, email } = await searchParams;
  // Never keep a customer email in the address bar: send anyone arriving with one to the same page without it.
  if (email !== undefined) {
    redirect(source ? `/thank-you?source=${encodeURIComponent(source)}` : "/thank-you");
  }
  const copy =
    source === "lead" || source === "strategy" || source === "merch"
      ? copyBySource[source]
      : copyBySource.default;

  return (
    <main
      id="main-content"
      className="flex min-h-screen flex-col items-center justify-center bg-cream px-6 py-24 text-center"
    >
      <CheckCircle2 size={48} strokeWidth={1.5} className="text-gold-text" />
      <span className="eyebrow mt-6">{copy.eyebrow}</span>
      <h1 className="mt-4 max-w-2xl text-4xl font-semibold text-onyx sm:text-5xl">
        {copy.headline}
      </h1>
      <p className="mt-4 max-w-md text-base leading-relaxed text-onyx/80 sm:text-base">
        {copy.message}
      </p>

      {source !== "merch" && (
        <div className="mt-8 flex max-w-md items-start gap-3 rounded-lg border border-gold/20 bg-cream-200 px-5 py-4 text-left shadow-card">
          <CalendarClock size={18} className="mt-0.5 shrink-0 text-gold-text" />
          <p className="text-xs leading-relaxed text-onyx/60">
            A calendar invite with your advisory call details will arrive in your inbox shortly.
          </p>
        </div>
      )}

      {source === "merch" && <MerchPurchaseTracker />}

      <CreateAccountPrompt />

      <div className="mt-10 flex flex-col gap-4 sm:flex-row">
        <Link
          href="/case-studies"
          className="group inline-flex items-center justify-center gap-2 rounded-full bg-gold px-8 py-3 text-sm font-semibold uppercase tracking-wide text-onyx transition hover:bg-gold-bright"
        >
          View Our Track Record
          <ArrowRight size={16} className="transition-transform group-hover:translate-x-1" />
        </Link>
        <Link
          href="/"
          className="inline-flex items-center justify-center gap-2 rounded-full border border-gold/40 px-8 py-3 text-sm font-semibold uppercase tracking-wide text-gold-text transition hover:bg-gold hover:text-onyx"
        >
          Return to War Room
        </Link>
      </div>
    </main>
  );
}
