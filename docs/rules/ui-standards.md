# UI Standards (Antigravity 2026)

## Core Principles
1. **Accessibility First**: All interactive components must follow WAI-ARIA standards.
2. **Deterministic UI**: Components must behave predictably across all devices.
3. **Headless Logic**: Use Radix UI for logic and Tailwind CSS for styling.

## Technical Requirements
- Use `@radix-ui/react-*` primitives for complex components (Dialog, Dropdown, Popover, etc.)
- Use `lucide-react` for icons.
- Use `clsx` and `tailwind-merge` for dynamic class management.
- All components must be stored in `components/ui/` within the project.

## Component Architecture
- **Reuse > Rebuild**: Do not write custom logic for standard UI patterns.
- **Revenue-First Design**: Focus on conversion-optimized components.
