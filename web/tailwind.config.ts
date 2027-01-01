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
        studio: {
          bg: "#090b10",
          surface: "#111520",
          border: "#22293d",
          accent: "#ef4444",
          cyan: "#06b6d4",
        },
      },
    },
  },
  plugins: [],
};

export default config;
