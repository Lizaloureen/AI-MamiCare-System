/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./index.html", "./src/**/*.{vue,js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: "#FF7D6E",
        "primary-dark": "#E25A4F",
        secondary: "#3C7E7B",
        accent: "#FFD58A",
        background: "#FFF8F3",
        surface: "#FFFFFF",
        "border-subtle": "#F3DFD7",
        "text-main": "#24333F",
        "text-muted": "#6B7280",
        "danger-soft": "#FDE2E0",
        "danger-text": "#B42318",
      },
      fontFamily: {
        grotesk: ['"Space Grotesk"', "sans-serif"],
        italiana: ['"Italiana"', "serif"],
        inter: ["Inter", "sans-serif"],
      },
      keyframes: {
        scroll: {
          "0%": { transform: "translateX(0%)" },
          "100%": { transform: "translateX(-50%)" },
        },
        scrollRight: {
          "0%": { transform: "translateX(-60%)" },
          "100%": { transform: "translateX(0%)" },
        },
        fadeIn: {
          "0%": { opacity: "0", transform: "translateY(-4px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        "scroll-loop": "scroll 40s linear infinite",
        "scroll-right": "scrollRight 40s linear infinite",
        "fadeIn": "fadeIn 0.4s ease-out",
      },
      boxShadow: {
        customPurple: "4px 10px 0 0 rgba(196, 169, 210, 0.5)",
      },
    },
  },
  plugins: [],
};
