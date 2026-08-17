/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0b0c0f",
          900: "#111318",
          800: "#171a21",
          700: "#1e222b",
          600: "#2a2f3a",
        },
        mist: "#9aa3b2",
        paper: "#ece8df",
        fact: "#7eb6ff",
        narr: "#e2b15c",
        spec: "#b7a0ff",
        slip: "#e07a5f",
        up: "#3dd68c",
        down: "#f07178",
      },
      fontFamily: {
        sans: [
          "PingFang SC",
          "Hiragino Sans GB",
          "Noto Sans SC",
          "ui-sans-serif",
          "system-ui",
          "sans-serif",
        ],
        mono: ["IBM Plex Mono", "SF Mono", "ui-monospace", "Menlo", "monospace"],
      },
      boxShadow: {
        panel: "0 0 0 1px rgba(255,255,255,0.04), 0 12px 40px rgba(0,0,0,0.28)",
      },
    },
  },
  plugins: [],
};
