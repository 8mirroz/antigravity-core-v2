# CLI Tool Template

Node.js + TypeScript + Commander baseline. Includes dry-run mode by default.

## Quick Start

```bash
npm install
npm run dev -- run --dry-run
npm run build && node dist/index.js run
```

## Checklist

- [ ] Rename in `package.json` (`name`, `bin`)
- [ ] Add commands to `src/index.ts`
- [ ] Always implement `--dry-run` for mutating commands
- [ ] Add exit code policy (0 = success, 1 = error)
