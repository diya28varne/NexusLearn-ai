import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        "bg-deep": "#050510",
        "bg-surface": "#0d0d1f",
        "bg-raised": "#1e1e3a",
        border: "#2a2850",
        purple: { DEFAULT: "#534AB7", lt: "#9990e8" },
        teal: "#1D9E75",
        amber: "#EF9F27",
        coral: "#D85A30",
        "text-pri": "#e0dff8",
        "text-sec": "#8884b0",
        "text-muted": "#4a4870",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      boxShadow: {
        glow: "0 0 20px rgba(83, 74, 183, 0.18)",
        "glow-teal": "0 0 20px rgba(29, 158, 117, 0.18)",
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};

export default config;
