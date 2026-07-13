import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./features/**/*.{ts,tsx}",
    "./hooks/**/*.{ts,tsx}",
    "../../packages/shared/src/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        card: "hsl(var(--card))",
        border: "hsl(var(--border))",
        muted: "hsl(var(--muted))",
        "muted-foreground": "hsl(var(--muted-foreground))",
        primary: "hsl(var(--primary))",
        secondary: "hsl(var(--secondary))",
        accent: "hsl(var(--accent))",
        danger: "hsl(var(--danger))",
        success: "hsl(var(--success))",
      },
      boxShadow: {
        panel: "0 28px 80px rgba(8, 25, 40, 0.12)",
      },
      borderRadius: {
        xl: "1.25rem",
      },
      backgroundImage: {
        "mesh-glow":
          "radial-gradient(circle at 20% 20%, rgba(255, 191, 91, 0.4), transparent 35%), radial-gradient(circle at 80% 0%, rgba(58, 152, 208, 0.25), transparent 30%), linear-gradient(160deg, rgba(255,255,255,0.95), rgba(240,247,250,0.92))",
      },
    },
  },
  plugins: [],
};

export default config;

