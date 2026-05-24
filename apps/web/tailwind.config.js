/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // dark command-center palette
        bg: {
          base: "#0a0e14",
          panel: "#111722",
          raised: "#1a2332",
        },
        accent: {
          urgent: "#ef4444",
          high: "#f97316",
          moderate: "#eab308",
          low: "#22c55e",
          info: "#3b82f6",
        },
      },
      fontFamily: {
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
    },
  },
  plugins: [],
};
