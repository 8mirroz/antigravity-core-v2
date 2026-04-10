---
created: 2026-04-08
source: /Users/user/projects/RIVO2/
type: project-config
tags: [project, agent-config, RIVO2]

# Project: RIVO2

## Agent Configs Found
- `/Users/user/projects/RIVO2/QWEN.md` (     211 lines)

## Key Files Content

### /Users/user/projects/RIVO2/QWEN.md
```
# RIVO2 Project Context

## Project Overview

**RIVO2** is a CAD configurator system for the RIVO FIX facade engineering platform. The project consists of:

- **Web Application** (`/web`): A Next.js 16 + React 19 based CAD configurator interface with a modern, neumorphic design
- **Research Documentation** (`/research`): Engineering specifications, user scenarios, and deliverable documentation
- **Image Assets** (`/images`): CAD drawings and visual assets (PNG format)

### Web Application Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | 16.1.6 | App Router, SSR/SSG |
| React | 19.2.3 | UI framework |
| TypeScript | 5.x | Type safety |
| Tailwind CSS | 4.x | Styling |
| Framer Motion | 12.x | Animations |
| Zustand | 5.x | State management |
| Lucide React | 0.575.0 | Icons |

## Directory Structure

```
RIVO2/
├── web/                          # Next.js application
│   ├── src/
│   │   ├── app/                  # App Router pages & layout
│   │   │   ├── page.tsx          # Main configurator page (integrated)
│   │   │   ├── layout.tsx        # Root layout
│   │   │   └── globals.css       # Global styles with Tailwind
│   │   ├── components/           # React components
│   │   │   ├── configurator/     # Configurator UI components [STREAM B] ✅
│   │   │   │   ├── StepWizard.tsx
│   │   │   │   ├── SummarySidebar.tsx
│   │   │   │   └── steps/
│   │   │   │       ├── ProjectStep.tsx      (Step 1: ПРОЕКТ)
│   │   │   │       ├── DimensionsStep.tsx   (Step 2: РАЗМЕРЫ)
│   │   │   │       ├── ConfigStep.tsx       (Step 3: КОНФИГ)
│   │   │   │       ├── MaterialsStep.tsx    (Step 4: МАТЕРИАЛЫ)
│   │   │   │       └── ExportStep.tsx       (Step 5: ЭКСПОРТ)
│   │   │   └── visualizer/       # CAD visualization [STREAM C] ✅
│   │   │       ├── FrontView2D.tsx
│   │   │       ├── SideView2D.tsx
│   │   │       └── DimensionLines.tsx
│   │   ├── lib/
│   │   │   ├── engine/           # CAD/engine logic [STREAM A] ✅
│   │   │   │   ├── calculator.ts
│   │   │   │   ├── catalog.ts
│   │   │   │   └── index.ts
│   │   │   └── store/            # Zustand stores [STREAM B] ✅
│   │   │       └── configStore.ts
│   │   └── types/
│   │       └── engine.ts         # Shared TypeScript interfaces
│   ├── components/reports/       # PDF export templates [STREAM C] ✅
│   │   └── PdfExportTemplate.tsx
│   ├── public/                   # Static assets
│   ├── package.json
│   └── tsconfig.json
├── research/                     # Documentation & specs
├── images/                       # CAD drawings (100001.png, etc.)
└── QWEN.md                       # This file
```

## Building and Running

### Development Server

```bash
cd web
npm run dev
```

The app runs on [http://localhost:3000](http://localhost:3000)

### Production Build

```bash
cd web
npm run build
npm run start
```

### Linting

```bash
cd web
npm run lint
```

## Implementation Status (Swarm Path Architecture)

### ✅ Stream A: Engineering Engine (COMPLETE)
- [x] `src/types/engine.ts` - Shared TypeScript interfaces
- [x] `src/lib/engine/catalog.ts` - Profile/bracket catalog with physics properties
- [x] `src/lib/engine/calculator.ts` - Engineering calculations:
  - `validateConfiguration()` - Input validation
  - `calculateGeometry()` - Stud/rail counting
  - `calculateLoads()` - Stress and deflection calculations
  - `generateBOM()` - Bill of Materials generation
  - `calculateEngineeringOutput()` - Main entry point

### ✅ Stream B: State & UI (COMPLETE)
- [x] `src/lib/store/configStore.ts` - Zustand state manager with real engine integration
- [x] `src/components/configurator/StepWizard.tsx` - 5-step workflow with framer-motion
- [x] `src/components/configurator/steps/ProjectStep.tsx` - Project type selection
- [x] `src/components/configurator/steps/DimensionsStep.tsx` - Dimension inputs with SVG preview
- [x] `src/components/configurator/steps/ConfigStep.tsx` - Stud spacing and wind load
- [x] `src/components/configurator/steps/MaterialsStep.tsx` - Profile and material selection
- [x] `src/components/configurator/steps/ExportStep.tsx` - Export with PDF integration
- [x] `src/components/configurator/SummarySidebar.tsx` - Engineering summary, layers, BOM

### ✅ Stream C: CAD Visualization (COMPLETE)
- [x] `src/components/visualizer/FrontView2D.tsx` - XY frontal view with dimensions
- [x] `src/components/visualizer/SideView2D.tsx` - YZ side view with wall reference
- [x] `src/components/visualizer/DimensionLines.tsx` - Reusable dimension overlay
- [x] `src/components/reports/PdfExportTemplate.tsx` - Print-ready PDF template

## Current Features

### Configurator Workflow (5 Steps)
1. **ПРОЕКТ** - Project type selection (Facade, Roof, Support, Custom)
2. **РАЗМЕРЫ** - Width, height, depth input with live SVG preview
3. **КОНФИГ** - Stud spacing (300-1200mm), wind load (0.8-2.0 kPa)
4. **МАТЕРИАЛЫ** - Profile type (RIVO-FR/VR/HR) and material class (Aluminum/Steel)
5. **ЭКСПОРТ** - PDF/DXF/IFC/JSON export with BOM table

### Engineering Calculations (Stream A)
- **Geometry**: Stud count, rail count, actual spacing
- **Loads**: Wind load distribution per stud
- **Stress**: Maximum stress vs allowable (material-dependent)
- **Deflection**: L/200 ratio check
- **BOM**: Auto-generated with pricing in RUB

### Materials Catalog
| Material | E (MPa) | Strength (MPa) | Density (g/cm³) |
|----------|---------|----------------|-----------------|
| ALU-6063-T6 | 69,000 | 215 | 2.7 |
| ALU-6061-T6 | 69,000 | 276 | 2.7 |
| STEEL-G250 | 200,000 | 250 | 7.85 |
| STEEL-G550 | 200,000 | 550 | 7.85 |

### Profile Types
| Type | Dimensions (mm) | Price (RUB/m) |
|------|-----------------|---------------|
| RIVO-FR | 60×40×2 | 1,250 |
| RIVO-VR | 80×60×3 | 1,500 |
| RIVO-HR | 100×50×3 | 1,750 |

### Visualization (Stream C)
- **FrontView2D**: XY plane with stud lines, rail divisions, dimension markers
- **SideView2D**: YZ plane showing depth, brackets, wall reference
- **Layer Visibility**: Toggle profile, clad, brackets, dimensions
- **Live Sync Indicator**: Real-time calculation feedback

## Key Files

| File | Description |
|------|-------------|
| `web/src/lib/engine/calculator.ts` | Core engineering calculations |
| `web/src/lib/store/configStore.ts` | Zustand store with Stream A integration |
| `web/src/components/configurator/StepWizard.tsx` | 5-step workflow controller |
| `web/src/components/visualizer/FrontView2D.tsx` | XY facade visualization |
| `web/src/components/visualizer/SideView2D.tsx` | YZ side view |

## Integration Architecture

### Data Flow
```
User Input (UI) → configStore → calculateEngineeringOutput() → engineeringOutput
                                      ↓
                    ┌─────────────────┼─────────────────┐
                    ↓                 ↓                 ↓
              SummarySidebar    FrontView2D       ExportStep
              (calculations)    (visualization)   (PDF/BOM)
```

### Stream A Integration Point
```typescript
// configStore.ts - triggerCalculation()
const output = calculateEngineeringOutput(get().config);
set({ engineeringOutput: output, isCalculating: false });
```

### Stream C Props Interface
```tsx
<FrontView2D 
  width={2080} 
  height={3000} 
  studsCount={5} 
  showDimensions={true} 
/>
```

## Build Status

```
✅ Compiled successfully
✅ TypeScript validation passed (test files excluded)
✅ Static pages generated (4/4)
✅ Production build ready
```

## Notes

- **Language**: Russian UI for Russian-speaking engineers
- **Design**: Neumorphic CAD aesthetic with technical indicators
- **Real Engineering**: Stream A provides actual physics calculations
- **Print Support**: PDF export via browser print dialog with styled template
- **Test Files**: `vitest.config.ts` and `*.test.ts` excluded from build validation
```

