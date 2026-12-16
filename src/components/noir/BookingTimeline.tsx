import { bookingPage } from "@/config/pillarsConfig";

export default function BookingTimeline() {
  const { whatHappensNext } = bookingPage;

  return (
    <section className="border-b border-gold/15 bg-cream px-6 py-16 sm:px-8 lg:px-12 lg:py-20">
      <div className="mx-auto max-w-6xl">
        <span className="eyebrow">{whatHappensNext.eyebrow}</span>
        <h2 className="mt-3 text-2xl text-onyx sm:text-3xl">From First Click to Strategy Call</h2>

        <div className="mt-12 grid grid-cols-1 gap-8 sm:grid-cols-3 sm:gap-8">
          {whatHappensNext.steps.map((step, index) => (
            <div key={step.step} className="flex flex-col items-start border-t border-gold/30 pt-6">
              <span className="font-heading text-3xl font-bold tracking-tight text-gold-text">
                {String(index + 1).padStart(2, "0")}
              </span>
              <span className="mt-2 font-heading text-xs font-bold uppercase tracking-wider text-onyx/60">
                {step.step}
              </span>
              <h3 className="mt-2 font-heading text-base font-semibold text-onyx sm:text-lg">
                {step.title}
              </h3>
              <p className="mt-2 text-base leading-relaxed text-onyx/60">{step.detail}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
