import Image from "next/image";

interface HeroImageProps {
  /** Desktop image, e.g. /images/hero-columns.webp. A phone-sized copy must exist next to it as <name>-828.webp. */
  src: string;
  alt: string;
  /** The image is the page's first big paint: fetch it at high priority. */
  priority?: boolean;
  className?: string;
}

/** Path of the phone-sized copy of a hero image. */
export function phoneHeroSrc(src: string) {
  return src.replace(/\.webp$/, "-828.webp");
}

/**
 * Full-bleed photo behind a dark overlay. Image optimization is off (see
 * next.config), so there is no automatic srcset: phones get a pre-made 828 px
 * copy through <picture> instead of the 1,300-1,600 px desktop file. Priority
 * images use fetchPriority rather than Next's preload link, which would make
 * phones download the desktop file as well.
 */
export default function HeroImage({
  src,
  alt,
  priority = false,
  className = "object-cover object-center",
}: HeroImageProps) {
  return (
    <picture>
      <source media="(max-width: 767px)" srcSet={phoneHeroSrc(src)} />
      <Image
        src={src}
        alt={alt}
        fill
        sizes="100vw"
        loading={priority ? "eager" : "lazy"}
        fetchPriority={priority ? "high" : "auto"}
        className={className}
      />
    </picture>
  );
}
