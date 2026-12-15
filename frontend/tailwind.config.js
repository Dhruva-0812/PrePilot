/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        sans: ["'Inter'", "system-ui", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      colors: {
        aurora: {
          bg: "#101827",
          surface: "#18243A",
          violet: "#7865F5",
          teal: "#35D6C0",
          amber: "#FFB86B",
          lightbg: "#F4F6FA",
          text: "#F8FAFC",
          muted: "#A7B2C5",
        },
      },
      borderRadius: {
        card: "16px",
      },
      boxShadow: {
        aurora: "0 12px 40px -12px rgba(8, 12, 24, 0.55)",
        glow: "0 0 32px -8px rgba(120, 101, 245, 0.35)",
      },
    },
  },
  plugins: [],
};
