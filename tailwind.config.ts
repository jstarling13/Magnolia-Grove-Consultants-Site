import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Off-white replaces true white everywhere: page surfaces use the cream
        // tiers and light ink on the dark bands uses this one.
        white: "#f5f3ee",
        // Light system, the site's base surface: DEFAULT = page, 100 = panel,
        // 200 = deeper well.
        cream: {
          DEFAULT: "#f7f5f0",
          100: "#efece4",
          200: "#e6e2d8",
        },
        // Dark system: header, footer, hero bands, closing CTAs, and the ink
        // color (text-onyx) on light surfaces.
        onyx: {
          DEFAULT: "#0b0b0b",
          100: "#1a1a1a",
          200: "#131313",
        },
        // The gold matches the online store (#c4a878); bright is its hover
        // shade and text is the dark version for small text on light surfaces.
        gold: {
          DEFAULT: "#c4a878",
          bright: "#d4bc96",
          dark: "#a48a5e",
          // Small-text gold for light surfaces (AA on every cream tier).
          text: "#7a5a12",
        },
        // Context tokens. The values live in globals.css and flip inside the
        // dark bands, so one class works on both surfaces.
        line: {
          DEFAULT: "var(--line)",
          strong: "var(--line-strong)",
        },
        cta: {
          DEFAULT: "var(--cta)",
          ink: "var(--cta-ink)",
          hover: "var(--cta-hover)",
        },
        tint: "var(--tint)",
        muted: {
          DEFAULT: "#cfcbc3",
          light: "#e8e5de",
        },
      },
      fontFamily: {
        sans: ["var(--font-sans)", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "sans-serif"],
        heading: [
          "var(--font-heading)",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "sans-serif",
        ],
      },
      // Squared corners sitewide; pills and dots still use rounded-full.
      borderRadius: {
        DEFAULT: "2px",
        md: "2px",
        lg: "2px",
      },
      maxWidth: {
        "8xl": "90rem",
      },
      animation: {
        "fade-up": "fadeUp 0.6s ease-out forwards",
      },
      keyframes: {
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(16px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
