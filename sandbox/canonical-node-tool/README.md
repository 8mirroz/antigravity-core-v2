# Canonical Node Tool

**Purpose:** Minimal TypeScript Node utility template for Antigravity workspace.

This is a reference implementation demonstrating the standard structure for lightweight TypeScript utilities.

## Structure

```
canonical-node-tool/
├── package.json      # Dependencies and scripts
├── tsconfig.json     # TypeScript configuration
├── src/
│   └── index.ts      # Entry point
└── README.md         # This file
```

## Installation

```bash
npm install
```

## Usage

### Development Mode
Run with hot reload using tsx:
```bash
npm run dev
```

### Build
Compile TypeScript to JavaScript:
```bash
npm run build
```

### Production
Run compiled code:
```bash
npm start
```

## Dependencies

- **TypeScript** - Type-safe JavaScript
- **tsx** - TypeScript execution for development
- **@types/node** - Node.js type definitions

## Standards

This template follows the [Antigravity Workspace Standard](../../configs/rules/WORKSPACE_STANDARD.md):
- ✅ Minimal dependencies
- ✅ Type safety (strict mode)
- ✅ Clear structure
- ✅ ESM modules
- ✅ Complete documentation
