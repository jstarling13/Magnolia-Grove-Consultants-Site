"use client";

import { useCallback, useEffect, useState } from "react";
import Image from "next/image";
import { usePathname, useRouter } from "next/navigation";
import { FocusTrap } from "focus-trap-react";
import { X } from "lucide-react";
import { FOCUS_RING_ON_DARK } from "@/components/global/focusRing";
import { readVertical, saveVertical } from "@/lib/verticalChoice";

// Shown once, only on the homepage (`/`), so a first-time visitor can
// self-select the political or business track. Every other page (invoices,
// login, legal, booking, merchandise, orders, 404) loads directly and relies
// on the header switch (VerticalSwitch). A returning visitor who chose
// business is sent from `/` to `/business`.
export default function VerticalGate() {
  const pathname = usePathname();
  const router = useRouter();
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (pathname !== "/") {
      setVisible(false);
      return;
    }

    const chosen = readVertical();
    if (chosen === "business") {
      router.replace("/business");
      return;
    }
    if (!chosen) setVisible(true);
  }, [pathname, router]);

  useEffect(() => {
    const shell = document.getElementById("app-shell");
    if (shell) {
      (shell as HTMLElement & { inert: boolean }).inert = visible;
    }
    document.body.style.overflow = visible ? "hidden" : "";
    return () => {
      if (shell) {
        (shell as HTMLElement & { inert: boolean }).inert = false;
      }
      document.body.style.overflow = "";
    };
  }, [visible]);

  const choose = useCallback(
    (value: "political" | "business") => {
      saveVertical(value);
      setVisible(false);
      if (value === "business") router.push("/business");
    },
    [router]
  );

  const dismiss = useCallback(() => {
    saveVertical("political");
    setVisible(false);
  }, []);

  if (!visible) return null;

  return (
    <div className="fixed inset-0 z-[999] flex items-center justify-center bg-onyx/95 px-6 backdrop-blur-sm">
      <FocusTrap
        active={visible}
        focusTrapOptions={{
          onDeactivate: dismiss,
          escapeDeactivates: true,
          clickOutsideDeactivates: false,
          fallbackFocus: "#vertical-gate-dialog",
        }}
      >
        <div
          id="vertical-gate-dialog"
          role="dialog"
          aria-modal="true"
          aria-labelledby="vertical-gate-title"
          tabIndex={-1}
          className="relative w-full max-w-2xl rounded-lg border border-gold/25 bg-onyx px-6 py-10 text-center shadow-2xl sm:px-10"
        >
          <button
            type="button"
            onClick={dismiss}
            aria-label="Close and continue to political campaigns"
            className={`absolute right-4 top-4 inline-flex h-11 w-11 items-center justify-center rounded-md text-muted-light transition-colors hover:bg-white/5 hover:text-gold-bright ${FOCUS_RING_ON_DARK}`}
          >
            <X size={20} aria-hidden="true" />
          </button>

          <Image
            src="/images/logo-magnolia-grove-white.webp"
            alt="Magnolia Grove Consultants"
            width={342}
            height={272}
            className="mx-auto h-16 w-auto"
          />
          <h2 id="vertical-gate-title" className="mt-6 text-2xl text-white sm:text-3xl">
            Welcome to Magnolia Grove
          </h2>
          <p className="mt-3 text-base leading-relaxed text-muted-light sm:text-base">
            We work with two kinds of clients. Which one are you?
          </p>

          <div className="mt-10 grid grid-cols-1 gap-4 sm:grid-cols-2">
            <button
              type="button"
              onClick={() => choose("political")}
              className={`group flex flex-col items-center gap-3 rounded-lg border border-gold/30 bg-onyx px-6 py-10 text-center transition-all hover:-translate-y-1 hover:border-gold/70 hover:shadow-[0_16px_40px_-12px_rgba(197,160,89,0.35)] ${FOCUS_RING_ON_DARK}`}
            >
              <span className="text-lg font-semibold text-white">Political Campaigns</span>
              <span className="text-sm text-muted-light">
                Candidates, PACs, and political organizations
              </span>
            </button>

            <button
              type="button"
              onClick={() => choose("business")}
              className={`group flex flex-col items-center gap-3 rounded-lg border border-gold/30 bg-onyx px-6 py-10 text-center transition-all hover:-translate-y-1 hover:border-gold/70 hover:shadow-[0_16px_40px_-12px_rgba(197,160,89,0.35)] ${FOCUS_RING_ON_DARK}`}
            >
              <span className="text-lg font-semibold text-white">Business & Organizations</span>
              <span className="text-sm text-muted-light">
                Businesses, nonprofits, and enterprise clients
              </span>
            </button>
          </div>
        </div>
      </FocusTrap>
    </div>
  );
}
