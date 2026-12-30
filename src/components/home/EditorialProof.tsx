import {
  about as politicalAbout,
  trustBadges as politicalBadges,
  trustBadgesLabel as politicalBadgesLabel,
} from "@/config/siteConfig";
import Reveal from "@/components/Reveal";

/** "Label: text" bullets from config, split for typographic treatment. */
function splitBullet(bullet: string) {
  const at = bullet.indexOf(":");
  return at === -1
    ? { lead: "", text: bullet }
    : { lead: bullet.slice(0, at), text: bullet.slice(at + 1).trim() };
}

/**
 * Quiet paper section after the hero: the positioning statement set like an
 * editorial standfirst, with the three working principles as a ruled list.
 * No cards, no pills: rules and type only.
 */
type Props = {
  about?: { eyebrow: string; headline: string; body: string; bullets: string[] };
  trustBadges?: { id: string; label: string }[];
  trustBadgesLabel?: string;
};

export default function EditorialProof({
  about = politicalAbout,
  trustBadges = politicalBadges,
  trustBadgesLabel = politicalBadgesLabel,
}: Props = {}) {
  return (
    <section className="section-padding border-b border-onyx/10 bg-cream-100">
      <div className="container-grove grid grid-cols-1 gap-12 lg:grid-cols-12 lg:gap-16">
        <Reveal className="lg:col-span-6">
          <span className="eyebrow">{about.eyebrow}</span>
          <h2 className="mt-4 text-balance text-4xl leading-tight sm:text-5xl">{about.headline}</h2>
          <p className="mt-6 max-w-xl text-lg leading-relaxed text-onyx/75">{about.body}</p>

          <div className="mt-10">
            <div className="rule-editorial" />
            <p className="caps-label mt-5 text-onyx/65">{trustBadgesLabel}</p>
            <ul className="mt-3 flex flex-wrap gap-x-2 gap-y-1 text-base font-medium text-onyx">
              {trustBadges.map((badge, index) => (
                <li key={badge.id}>
                  {badge.label}
                  {index < trustBadges.length - 1 && (
                    <span className="pl-2 text-gold-text" aria-hidden="true">
                      /
                    </span>
                  )}
                </li>
              ))}
            </ul>
          </div>
        </Reveal>

        <Reveal delayMs={100} className="lg:col-span-6">
          <ol className="hairline-rows border-y border-onyx/15">
            {about.bullets.map((bullet, index) => {
              const { lead, text } = splitBullet(bullet);
              return (
                <li key={bullet} className="grid grid-cols-[3rem_1fr] gap-4 py-7">
                  <span className="pt-1 font-sans text-sm font-semibold tabular-nums text-gold-text">
                    {String(index + 1).padStart(2, "0")}
                  </span>
                  <div>
                    {lead && <h3 className="text-xl text-onyx">{lead}</h3>}
                    <p className="mt-2 text-base leading-relaxed text-onyx/75">{text}</p>
                  </div>
                </li>
              );
            })}
          </ol>
        </Reveal>
      </div>
    </section>
  );
}
