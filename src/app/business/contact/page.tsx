import type { Metadata } from "next";
import { businessLeadForm, businessContactDetails } from "@/config/businessConfig";
import BusinessLeadForm from "@/components/business/LeadForm";

export const metadata: Metadata = {
  title: "Contact | Magnolia Grove Consultants",
  description: businessLeadForm.subtitle,
};

export default function BusinessContactPage() {
  return (
    <section className="bg-cream-100 px-6 py-20 sm:px-8 lg:px-12 lg:py-28">
      <div className="container-grove grid grid-cols-1 items-start gap-14 lg:grid-cols-[minmax(0,0.85fr)_minmax(0,1.15fr)] lg:gap-20">
        <div>
          <span className="eyebrow">{businessLeadForm.eyebrow}</span>
          <h1 className="mt-3 text-4xl sm:text-5xl">{businessLeadForm.headline}</h1>
          <p className="mt-4 max-w-md text-base leading-relaxed text-onyx/60">
            {businessLeadForm.subtitle}
          </p>

          <div className="mt-10 flex flex-col gap-5">
            {businessContactDetails.map((detail) => {
              const content = (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-onyx/60">
                    {detail.label}
                  </p>
                  <p className="mt-1 text-sm font-medium text-onyx">{detail.value}</p>
                </div>
              );

              return detail.href ? (
                <a key={detail.label} href={detail.href} className="group">
                  {content}
                </a>
              ) : (
                <div key={detail.label}>{content}</div>
              );
            })}
          </div>
        </div>

        <BusinessLeadForm />
      </div>
    </section>
  );
}
