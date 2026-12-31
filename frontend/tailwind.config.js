/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        industrial: {
          50: "#f4f6f8",
          100: "#e6eaef",
          200: "#cbd5e1",
          500: "#475569",
          700: "#1e293b",
          800: "#0f172a",
          900: "#090e1a",
        },
      },
    },
  },
  plugins: [],
};
