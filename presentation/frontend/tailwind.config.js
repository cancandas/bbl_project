/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "Segoe UI", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "Consolas", "monospace"],
      },
      colors: {
        navy: {
          950: "#060b16",
          900: "#0b1120",
          850: "#0f172a",
          800: "#131f38",
          700: "#1e293b",
        },
      },
    },
  },
  plugins: [],
};
