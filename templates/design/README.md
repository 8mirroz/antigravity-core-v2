# Design Templates

This folder contains reusable design templates aligned with Antigravity Design System.

## Files
- `base-theme.css`: canonical CSS variables for tokens
- `tailwind.theme.preset.ts`: Tailwind extension using CSS variables

## Usage
1. Import `base-theme.css` in your app root.
2. Merge `antigravityThemePreset.theme.extend` into your Tailwind config.
3. Keep business/project overrides in project-level CSS variables.
