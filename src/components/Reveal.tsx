import type { CSSProperties } from "react";

interface RevealProps {
  children: React.ReactNode;
  className?: string;
  delayMs?: number;
  variant?: "scale-up" | "fade-left" | "fade-right";
}

/**
 * Fades its content in as it scrolls into view, using CSS scroll-driven
 * animations (see `.animate-in` in globals.css). No JavaScript: the content is
 * in the server HTML and visible from the first paint, so nothing above the
 * fold waits on hydration, and browsers without scroll timelines (or with
 * reduced motion on) simply show it.
 *
 * `delayMs` staggers siblings: each 100 ms starts the fade a little later in
 * the element's entry into the viewport.
 */
export default function Reveal({ children, className = "", delayMs = 0, variant }: RevealProps) {
  const style = delayMs
    ? ({ "--reveal-shift": `${Math.min(delayMs / 25, 30)}%` } as CSSProperties)
    : undefined;
  return (
    <div data-variant={variant} className={`animate-in ${className}`} style={style}>
      {children}
    </div>
  );
}
