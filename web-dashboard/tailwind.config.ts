import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        campus: {
          bg: "#0a0e17",
          panel: "#111827",
          card: "#1a2234",
          accent: "#3b82f6",
          glow: "#6366f1",
          success: "#22c55e",
          warn: "#f59e0b",
        },
      },
      fontFamily: {
        sans: ["Segoe UI", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
