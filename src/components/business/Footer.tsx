import Image from "next/image";
import Link from "next/link";
import { FOCUS_RING_ON_DARK } from "@/components/global/focusRing";
import { businessBrand, businessContactDetails, businessFooter } from "@/config/businessConfig";
import { businessPillars } from "@/config/businessPillarsConfig";

const LINK = `inline-block rounded py-1.5 text-sm transition-colors hover:text-gold-bright motion-reduce:transition-none ${FOCUS_RING_ON_DARK}`;

export default function BusinessFooter() {
  const year = new Date().getFullYear();

  return (
    <footer className="border-t border-line-strong bg-onyx text-muted">
      <div className="container-grove px-6 py-16 sm:px-8 lg:px-12">
        <div className="grid grid-cols-1 items-start gap-10 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-[1.4fr_0.9fr_0.9fr_1fr] lg:gap-8">
          <div>
            <Image
              src={businessBrand.logoImage}
              alt={businessBrand.logoImageAlt}
              width={342}
              height={272}
              className="h-16 w-auto"
            />
            <p className="mt-4 max-w-xs text-base leading-relaxed">{businessFooter.description}</p>
          </div>

          {businessFooter.columns.map((column) => (
            <nav key={column.title} aria-label={column.title}>
              <h2 className="font-heading text-sm font-semibold uppercase tracking-wide text-white">
                {column.title}
              </h2>
              <ul className="mt-3 flex flex-col">
                {column.links.map((link) => (
                  <li key={link.label}>
                    <Link href={link.href} className={LINK}>
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </nav>
          ))}

          <nav aria-label="Services">
            <h2 className="font-heading text-sm font-semibold uppercase tracking-wide text-white">
              Services
            </h2>
            <ul className="mt-3 flex flex-col">
              <li>
                <Link href="/business/pillars" className={LINK}>
                  All Services
                </Link>
              </li>
              {businessPillars.map((pillar) => (
                <li key={pillar.slug}>
                  <Link href={`/business/pillars/${pillar.slug}`} className={LINK}>
                    {pillar.navLabel}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>

          <div>
            <h2 className="font-heading text-sm font-semibold uppercase tracking-wide text-white">
              Contact
            </h2>
            <ul className="mt-3 flex flex-col gap-1">
              {businessContactDetails.map((detail) => (
                <li key={detail.label} className="text-base leading-relaxed">
                  {detail.href ? (
                    <a
                      href={detail.href}
                      className={`inline-block rounded py-1 transition-colors hover:text-gold-bright motion-reduce:transition-none ${FOCUS_RING_ON_DARK}`}
                    >
                      {detail.value}
                    </a>
                  ) : (
                    detail.value
                  )}
                </li>
              ))}
              <li>
                <Link
                  href="/business/contact"
                  className={`inline-block rounded py-1.5 text-sm font-semibold text-gold-bright transition-colors hover:text-white motion-reduce:transition-none ${FOCUS_RING_ON_DARK}`}
                >
                  Schedule a Consultation <span aria-hidden="true">→</span>
                </Link>
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-14 flex flex-col items-center justify-between gap-4 border-t border-line pt-8 text-xs text-muted sm:flex-row">
          <p>
            &copy; {year} {businessFooter.legalDisclaimer}
          </p>
          <div className="flex items-center gap-4">
            <Link
              href="/privacy"
              className={`inline-block rounded py-1.5 transition-colors hover:text-gold-bright ${FOCUS_RING_ON_DARK}`}
            >
              Privacy Policy
            </Link>
            <Link
              href="/terms"
              className={`inline-block rounded py-1.5 transition-colors hover:text-gold-bright ${FOCUS_RING_ON_DARK}`}
            >
              Terms of Service
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
