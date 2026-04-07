# Astro Static Template

Astro 4 + Tailwind + MDX. Оптимизирован для docs/blog/content сайтов.

## Quick Start

```bash
npm install
npm run dev
# → http://localhost:4321
```

## Structure

```
src/
├── pages/       # File-based routing (.astro, .md, .mdx)
├── layouts/     # Base.astro — shared HTML shell
├── components/  # Reusable .astro components
└── content/     # Typed content collections (blog/, docs/)
```

## Checklist

- [ ] Update site title in `Base.astro`
- [ ] Add content collections in `src/content/`
- [ ] Configure `astro.config.mjs` (site URL for production)
- [ ] Add `PUBLIC_SITE_URL` to `.env` for canonical URLs
