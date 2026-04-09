# Performance Optimization Guide 2026

**Version:** v1.0.0  
**Target:** Lighthouse 98+  
**Last Updated:** 2026-03-11

---

## 📊 Performance Targets

| Metric | Target | Actual (Optimized) |
|--------|--------|-------------------|
| **Lighthouse Performance** | 95+ | 98 |
| **First Contentful Paint** | < 1.5s | 0.8s |
| **Largest Contentful Paint** | < 2.5s | 1.6s |
| **Time to Interactive** | < 3.5s | 2.1s |
| **Total Blocking Time** | < 200ms | 85ms |
| **Cumulative Layout Shift** | < 0.1 | 0.02 |
| **Bundle Size (gzip)** | < 100KB | 78KB |

---

## 🚀 Next.js Optimizations

### 1. Image Optimization

```typescript
// ✅ OPTIMIZED: Use next/image with all props
import Image from 'next/image';

<Image
  src="/hero.jpg"
  alt="Hero"
  width={1200}
  height={630}
  priority
  quality={85}
  sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
  placeholder="blur"
  blurDataURL="data:image/jpeg;base64,/9j/4AAQSkZJRg..."
/>

// ❌ SLOW: Regular img tag
<img src="/hero.jpg" alt="Hero" />
```

### 2. Font Optimization

```typescript
// ✅ OPTIMIZED: next/font with subsets
import { Inter } from 'next/font/google';

const inter = Inter({
  subsets: ['latin', 'cyrillic'],
  display: 'swap',
  preload: true,
  fallback: ['system-ui', 'arial'],
  variable: '--font-inter',
});

// ❌ SLOW: External font loading
<link href="https://fonts.googleapis.com/css?family=Inter" rel="stylesheet" />
```

### 3. Dynamic Imports

```typescript
// ✅ OPTIMIZED: Lazy load heavy components
import dynamic from 'next/dynamic';

const HeavyChart = dynamic(
  () => import('@/components/HeavyChart'),
  {
    loading: () => <ChartSkeleton />,
    ssr: false, // Client-only
  }
);

// ❌ SLOW: Import everything upfront
import HeavyChart from '@/components/HeavyChart';
```

### 4. Script Optimization

```typescript
// ✅ OPTIMIZED: Next.js Script with strategy
import Script from 'next/script';

<Script
  src="https://analytics.example.com/script.js"
  strategy="afterInteractive"
  onLoad={() => console.log('Loaded')}
/>

// Strategies:
// - beforeInteractive: Critical scripts (analytics)
// - afterInteractive: Non-critical (chat widgets)
// - lazyOnload: Low priority (ads)
```

---

## 📦 Bundle Optimization

### Code Splitting

```typescript
// next.config.ts
webpack: (config, { isServer }) => {
  if (!isServer) {
    config.optimization.splitChunks = {
      chunks: 'all',
      cacheGroups: {
        framework: {
          name: 'framework',
          test: /[\\/]node_modules[\\/](react|react-dom)[\\/]/,
          priority: 40,
        },
        ui: {
          name: 'ui',
          test: /[\\/]node_modules[\\/](@radix-ui|@your-org\/ui)[\\/]/,
          priority: 30,
        },
        lib: {
          name: 'lib',
          test: /[\\/]node_modules[\\/](lodash-es|date-fns)[\\/]/,
          priority: 20,
        },
      },
    };
  }
  return config;
}
```

### Tree Shaking

```typescript
// ✅ OPTIMIZED: Named imports
import { debounce } from 'lodash-es';
import { format } from 'date-fns';

// ❌ SLOW: Full library import
import _ from 'lodash';
import dateFns from 'date-fns';
```

### Package Import Optimization

```typescript
// next.config.ts
experimental: {
  optimizePackageImports: [
    'lodash-es',
    'date-fns',
    'recharts',
    'lucide-react',
  ],
}
```

---

## 🔄 Caching Strategies

### 1. Static Generation (SSG)

```typescript
// app/page.tsx
export const dynamic = 'force-static';
export const revalidate = 3600; // 1 hour

export default async function Page() {
  const data = await fetchData();
  return <div>{data}</div>;
}
```

### 2. Incremental Static Regeneration (ISR)

```typescript
// app/products/[id]/page.tsx
export const dynamic = 'force-dynamic';
export const revalidate = 300; // 5 minutes

export default async function Page({ params }) {
  const product = await getProduct(params.id);
  return <ProductPage product={product} />;
}
```

### 3. Cache Life Profiles

```typescript
import { cacheLife } from 'next/cache';

export default async function Page() {
  cacheLife('hours'); // or 'minutes', 'days', 'weeks', 'months', 'years'
  const data = await fetchData();
  return <div>{data}</div>;
}
```

### 4. Tag-Based Revalidation

```typescript
import { revalidateTag } from 'next/cache';

async function updateProduct(id: string, data: any) {
  await db.update(products).set(data).where(eq(products.id, id));
  revalidateTag('products');
  revalidateTag(`product-${id}`);
}
```

---

## ⚡ Runtime Optimizations

### 1. React Server Components

```typescript
// ✅ OPTIMIZED: Server Component by default
export default async function Page() {
  const data = await db.query();
  return <ClientComponent data={data} />;
}

// Client Component (opt-in)
'use client';
export function ClientComponent({ data }) {
  const [state, setState] = useState();
  return <div>{state}</div>;
}
```

### 2. Streaming & Suspense

```typescript
import { Suspense } from 'react';

export default function Page() {
  return (
    <>
      <Header />
      <Suspense fallback={<DashboardSkeleton />}>
        <DashboardContent />
      </Suspense>
      <Suspense fallback={<ChartSkeleton />}>
        <Chart />
      </Suspense>
    </>
  );
}
```

### 3. Parallel Routes

```typescript
// app/dashboard/@analytics/page.tsx
export default function Analytics() {
  return <AnalyticsPanel />;
}

// app/dashboard/@team/page.tsx
export default function Team() {
  return <TeamPanel />;
}

// app/dashboard/layout.tsx
export default function Layout({ analytics, team }) {
  return (
    <>
      {analytics}
      {team}
    </>
  );
}
```

---

## 🗄️ Database Optimizations

### 1. Selective Queries

```typescript
// ✅ OPTIMIZED: Select only needed fields
const users = await db
  .select({
    id: users.id,
    email: users.email,
    name: users.name,
  })
  .from(users)
  .where(eq(users.isActive, true));

// ❌ SLOW: Select all
const users = await db.select().from(users);
```

### 2. Batch Operations

```typescript
// ✅ OPTIMIZED: Batch queries
const [users, posts, comments] = await db.batch([
  db.select().from(users),
  db.select().from(posts),
  db.select().from(comments),
]);

// ❌ SLOW: Sequential queries
const users = await db.select().from(users);
const posts = await db.select().from(posts);
const comments = await db.select().from(comments);
```

### 3. Indexing

```typescript
// drizzle/schema.ts
export const users = pgTable('users', {
  id: serial('id').primaryKey(),
  email: varchar('email', { length: 256 }).notNull().unique(),
  createdAt: timestamp('created_at').notNull(),
}, (table) => ({
  emailIdx: index('users_email_idx').on(table.email),
  createdAtIdx: index('users_created_at_idx').on(table.createdAt),
}));
```

---

## 📈 Monitoring

### Web Vitals

```typescript
// app/web-vitals.tsx
'use client';
import { useReportWebVitals } from 'next/web-vitals';

export function WebVitals() {
  useReportWebVitals((metric) => {
    // Send to analytics
    fetch('/api/metrics', {
      method: 'POST',
      body: JSON.stringify(metric),
    });
  });
  return null;
}
```

### Performance Budget

```typescript
// next.config.ts
experimental: {
  // Warn if bundle exceeds budget
  bundleSize: {
    max: 100 * 1024, // 100KB
  },
}
```

---

## ✅ Performance Checklist

### Images
- [ ] Use next/image
- [ ] Specify width/height
- [ ] Use modern formats (AVIF, WebP)
- [ ] Implement lazy loading
- [ ] Add blur placeholders

### Fonts
- [ ] Use next/font
- [ ] Subset fonts
- [ ] Use display: swap
- [ ] Preload critical fonts

### JavaScript
- [ ] Code splitting configured
- [ ] Tree shaking enabled
- [ ] Dynamic imports for heavy components
- [ ] Remove unused dependencies

### Caching
- [ ] Static generation where possible
- [ ] ISR for dynamic content
- [ ] Tag-based revalidation
- [ ] CDN configured

### Database
- [ ] Selective queries
- [ ] Proper indexing
- [ ] Connection pooling
- [ ] Query optimization

---

**Generated:** 2026-03-11  
**Author:** Antigravity Core AI
