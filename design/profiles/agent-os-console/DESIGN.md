# DESIGN.md — Agent OS Console Design Profile

## Overview
- **Profile ID:** agent-os-console
- **Aesthetic Direction:** Operational Dark / High Density Monitoring / Modern Glassmorphism Accent
- **Design Intelligence Source:** Refero Styles (Snapshot 2026-07-29)

## Principles
1. **Dense Information:** Максимальное отображение статусов, логов и метрик без визуального шума.
2. **Clear Runtime Status:** Четкое цветовое кодирование состояний (Running, Waiting Approval, Completed, Failed).
3. **Restrained Motion:** Микро-анимации только на изменении статуса или кликах.
4. **Explicit Human Approval:** Карточки подтверждения человека (HITL) выделены особым фокусным акцентом.

## Color System
- **Background Root:** `#0B0F19`
- **Surface Elevation 1:** `#111827`
- **Surface Elevation 2:** `#1F2937`
- **Border Subtle:** `#374151`
- **Accent Primary:** `#6366F1` (Indigo Glow)
- **Status Success:** `#10B981` (Emerald)
- **Status Warning/Approval:** `#F59E0B` (Amber)
- **Status Danger/Error:** `#EF4444` (Rose)

## Typography & Spacing
- **Font Family:** Inter, system-ui, sans-serif
- **Code Font:** JetBrains Mono, Fira Code, monospace
- **Base Grid:** 4px / 8px / 16px / 24px
