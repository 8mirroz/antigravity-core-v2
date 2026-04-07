export const antigravityThemePreset = {
  darkMode: ["class", '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        primary:   { DEFAULT: "var(--ag-color-primary)",   hover: "var(--ag-color-primary-hover)", muted: "var(--ag-color-primary-muted)" },
        secondary: "var(--ag-color-secondary)",
        accent:    "var(--ag-color-accent)",
        success:   "var(--ag-color-success)",
        warning:   "var(--ag-color-warning)",
        danger:    "var(--ag-color-danger)",
        bg: {
          base:     "var(--ag-bg-base)",
          surface:  "var(--ag-bg-surface)",
          elevated: "var(--ag-bg-elevated)",
          overlay:  "var(--ag-bg-overlay)",
        },
        text: {
          primary:   "var(--ag-text-primary)",
          secondary: "var(--ag-text-secondary)",
          muted:     "var(--ag-text-muted)",
          inverse:   "var(--ag-text-inverse)",
        },
        border: {
          DEFAULT: "var(--ag-border)",
          strong:  "var(--ag-border-strong)",
          focus:   "var(--ag-border-focus)",
        },
      },
      fontFamily: {
        sans: ["var(--ag-font-sans)"],
        mono: ["var(--ag-font-mono)"],
      },
      spacing: {
        1:  "var(--ag-space-1)",
        2:  "var(--ag-space-2)",
        3:  "var(--ag-space-3)",
        4:  "var(--ag-space-4)",
        5:  "var(--ag-space-5)",
        6:  "var(--ag-space-6)",
        8:  "var(--ag-space-8)",
        10: "var(--ag-space-10)",
        12: "var(--ag-space-12)",
        16: "var(--ag-space-16)",
      },
      borderRadius: {
        sm:   "var(--ag-radius-sm)",
        md:   "var(--ag-radius-md)",
        lg:   "var(--ag-radius-lg)",
        xl:   "var(--ag-radius-xl)",
        "2xl":"var(--ag-radius-2xl)",
        full: "var(--ag-radius-full)",
      },
      boxShadow: {
        sm:   "var(--ag-shadow-sm)",
        md:   "var(--ag-shadow-md)",
        lg:   "var(--ag-shadow-lg)",
        xl:   "var(--ag-shadow-xl)",
        glow: "var(--ag-shadow-glow)",
      },
      transitionDuration: {
        fast: "var(--ag-duration-fast)",
        base: "var(--ag-duration-base)",
        slow: "var(--ag-duration-slow)",
      },
      transitionTimingFunction: {
        "ease-out-expo": "var(--ag-ease-out)",
      },
      zIndex: {
        raised:  "var(--ag-z-raised)",
        overlay: "var(--ag-z-overlay)",
        modal:   "var(--ag-z-modal)",
        toast:   "var(--ag-z-toast)",
        tooltip: "var(--ag-z-tooltip)",
      },
      backdropBlur: {
        glass: "var(--ag-glass-blur)",
      },
    },
  },
} as const;
