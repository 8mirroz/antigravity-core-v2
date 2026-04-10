# Testing Best Practices 2026

**Version:** v1.0.0  
**Stack:** Vitest + Playwright + Testing Library  
**Target:** 80%+ coverage

---

## 🧪 Testing Pyramid

```
                    /\
                   /  \
                  / E2E \       Playwright (10%)
                 /________\
                /          \
               /Integration/        MSW + Vitest (20%)
              /____________\
             /              \
            /    Unit Tests   \    Vitest (70%)
           /__________________\
```

---

## ⚡ Vitest Configuration

### Installation

```bash
pnpm add -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom happy-dom
```

### Configuration File

```typescript
// vitest.config.ts
import { defineConfig } from 'vitest/config';
import path from 'path';

export default defineConfig({
  test: {
    // Environment
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./tests/setup.ts'],
    
    // Coverage
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      threshold: {
        lines: 80,
        functions: 80,
        branches: 80,
        statements: 80,
      },
      include: ['src/**/*.{ts,tsx}'],
      exclude: [
        'src/**/*.d.ts',
        'src/**/*.{test,spec}.{ts,tsx}',
        'src/lib/env.ts',
        'src/instrumentation.ts',
      ],
    },
    
    // Include/Exclude
    include: ['tests/unit/**/*.test.{ts,tsx}'],
    exclude: ['tests/e2e/**', 'node_modules', 'dist'],
    
    // Performance
    pool: 'forks',
    poolOptions: {
      forks: {
        minForks: 1,
        maxForks: 4,
      },
    },
    
    // Retry flaky tests
    retry: 2,
    
    // Test timeout
    testTimeout: 5000,
    
    // Hook timeout
    hookTimeout: 10000,
  },
  
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
});
```

### Setup File

```typescript
// tests/setup.ts
import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterAll, afterEach, beforeAll, vi } from 'vitest';
import { server } from './mocks/node';

// Mock environment variables
beforeAll(() => {
  vi.stubEnv('NEXT_PUBLIC_APP_URL', 'http://localhost:3000');
  vi.stubEnv('NEXT_PUBLIC_SENTRY_DSN', '');
  
  // Start MSW server
  server.listen({ onUnhandledRequest: 'error' });
});

// Cleanup after each test
afterEach(() => {
  cleanup();
  server.resetHandlers();
  vi.clearAllMocks();
});

// Close server after all tests
afterAll(() => {
  server.close();
});

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation((query) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
});

// Mock IntersectionObserver
global.IntersectionObserver = class IntersectionObserver {
  constructor() {}
  observe() {}
  unobserve() {}
  disconnect() {}
} as any;
```

---

## 🧩 Unit Tests

### Component Tests

```typescript
// tests/unit/components/Button.test.tsx
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, it, expect, vi } from 'vitest';
import { Button } from '@/components/ui/button';
import { ArrowRight } from 'lucide-react';

describe('Button', () => {
  it('renders button with children', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  it('applies variant classes correctly', () => {
    render(<Button variant="destructive">Delete</Button>);
    expect(screen.getByText('Delete')).toHaveClass('bg-destructive');
  });

  it('applies size classes correctly', () => {
    render(<Button size="sm">Small</Button>);
    expect(screen.getByText('Small')).toHaveClass('h-9');
  });

  it('handles click events', async () => {
    const handleClick = vi.fn();
    const user = userEvent.setup();

    render(<Button onClick={handleClick}>Click</Button>);
    await user.click(screen.getByText('Click'));

    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it('is disabled when disabled prop is set', async () => {
    const handleClick = vi.fn();
    const user = userEvent.setup();

    render(<Button disabled onClick={handleClick}>Disabled</Button>);
    await user.click(screen.getByText('Disabled'));

    expect(handleClick).not.toHaveBeenCalled();
    expect(screen.getByText('Disabled')).toBeDisabled();
  });

  it('renders icon when provided', () => {
    render(
      <Button icon={<ArrowRight data-testid="icon" />}>
        Continue
      </Button>
    );
    expect(screen.getByTestId('icon')).toBeInTheDocument();
  });

  it('forwards ref correctly', () => {
    const ref = vi.fn();
    render(<Button ref={ref}>Button</Button>);
    expect(ref).toHaveBeenCalledTimes(1);
  });

  it('supports asChild prop for polymorphism', () => {
    render(
      <Button asChild>
        <a href="/link">Link Button</a>
      </Button>
    );
    expect(screen.getByText('Link Button')).toHaveAttribute('href', '/link');
  });

  it('is accessible', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByRole('button')).toBeInTheDocument();
  });
});
```

### Hook Tests

```typescript
// tests/unit/hooks/use-toast.test.ts
import { renderHook, act } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { useToast } from '@/hooks/use-toast';

describe('useToast', () => {
  it('returns default state', () => {
    const { result } = renderHook(() => useToast());
    
    expect(result.current.toasts).toEqual([]);
  });

  it('adds toast when toast() is called', () => {
    const { result } = renderHook(() => useToast());

    act(() => {
      result.current.toast({
        title: 'Test',
        description: 'Test description',
      });
    });

    expect(result.current.toasts).toHaveLength(1);
    expect(result.current.toasts[0].title).toBe('Test');
  });

  it('removes toast after duration', () => {
    vi.useFakeTimers();
    const { result } = renderHook(() => useToast());

    act(() => {
      result.current.toast({
        title: 'Test',
        duration: 1000,
      });
    });

    expect(result.current.toasts).toHaveLength(1);

    act(() => {
      vi.advanceTimersByTime(1000);
    });

    expect(result.current.toasts).toHaveLength(0);
    vi.useRealTimers();
  });

  it('dismisses toast manually', () => {
    const { result } = renderHook(() => useToast());

    act(() => {
      result.current.toast({ id: 'test', title: 'Test' });
    });

    act(() => {
      result.current.dismiss('test');
    });

    expect(result.current.toasts).toHaveLength(0);
  });
});
```

### Utility Tests

```typescript
// tests/unit/lib/utils.test.ts
import { describe, it, expect } from 'vitest';
import { cn, nFormatter, capitalize, truncate } from '@/lib/utils';

describe('cn utility', () => {
  it('merges tailwind classes correctly', () => {
    expect(cn('px-2', 'px-4')).toBe('px-4');
    expect(cn('text-red-500', 'text-blue-500')).toBe('text-blue-500');
  });

  it('handles conditional classes', () => {
    const isActive = true;
    expect(cn('base', isActive && 'active')).toBe('base active');
  });

  it('handles falsy values', () => {
    expect(cn('base', false, undefined, null)).toBe('base');
  });
});

describe('nFormatter', () => {
  it('formats numbers correctly', () => {
    expect(nFormatter(1000)).toBe('1k');
    expect(nFormatter(1500)).toBe('1.5k');
    expect(nFormatter(1000000)).toBe('1M');
  });

  it('handles negative numbers', () => {
    expect(nFormatter(-1000)).toBe('-1k');
  });
});

describe('capitalize', () => {
  it('capitalizes first letter', () => {
    expect(capitalize('hello')).toBe('Hello');
  });

  it('handles empty strings', () => {
    expect(capitalize('')).toBe('');
  });
});

describe('truncate', () => {
  it('truncates long strings', () => {
    expect(truncate('hello world', 5)).toBe('hello...');
  });

  it('does not truncate short strings', () => {
    expect(truncate('hi', 10)).toBe('hi');
  });
});
```

---

## 🔌 Integration Tests

### API Tests with MSW

```typescript
// tests/mocks/handlers.ts
import { http, HttpResponse } from 'msw';

export const handlers = [
  // Users API
  http.post('/api/trpc/users.getUser', async ({ request }) => {
    return HttpResponse.json({
      result: {
        data: {
          id: '1',
          email: 'test@example.com',
          name: 'Test User',
        },
      },
    });
  }),

  http.post('/api/trpc/users.update', async ({ request }) => {
    const body = await request.json();
    return HttpResponse.json({
      result: {
        data: {
          id: '1',
          ...body,
        },
      },
    });
  }),

  // Auth API
  http.post('/api/auth/login', async ({ request }) => {
    return HttpResponse.json({
      user: { id: '1', email: 'test@example.com' },
      token: 'fake-token',
    });
  }),
];
```

```typescript
// tests/mocks/node.ts
import { setupServer } from 'msw/node';
import { handlers } from './handlers';

export const server = setupServer(...handlers);
```

```typescript
// tests/integration/api/users.test.ts
import { describe, it, expect, beforeAll, afterAll, afterEach } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { server } from '../../mocks/node';
import { trpc } from '@/lib/trpc/client';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
    },
  });
  
  return ({ children }) => (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  );
};

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

describe('Users API', () => {
  it('fetches user by id', async () => {
    const { result } = renderHook(
      () => trpc.users.getUser.useQuery({ id: '1' }),
      { wrapper: createWrapper() }
    );

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(result.current.data).toEqual({
      id: '1',
      email: 'test@example.com',
      name: 'Test User',
    });
  });

  it('updates user', async () => {
    const { result } = renderHook(
      () => trpc.users.update.useMutation(),
      { wrapper: createWrapper() }
    );

    result.current.mutate({
      id: '1',
      email: 'updated@example.com',
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(result.current.data).toEqual({
      id: '1',
      email: 'updated@example.com',
    });
  });
});
```

---

## 🎭 E2E Tests (Playwright)

### Configuration

```typescript
// playwright.config.ts
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
    {
      name: 'Mobile Chrome',
      use: { ...devices['Pixel 5'] },
    },
    {
      name: 'Mobile Safari',
      use: { ...devices['iPhone 12'] },
    },
  ],
  webServer: {
    command: 'pnpm dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
  },
});
```

### Authentication Flow

```typescript
// tests/e2e/auth.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Authentication', () => {
  test('shows login page', async ({ page }) => {
    await page.goto('/login');

    await expect(page).toHaveTitle(/Login/);
    await expect(page.getByPlaceholder('Email')).toBeVisible();
    await expect(page.getByPlaceholder('Password')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Sign in' })).toBeVisible();
  });

  test('login with valid credentials', async ({ page }) => {
    await page.goto('/login');

    await page.fill('[name=email]', 'test@example.com');
    await page.fill('[name=password]', 'password123');
    await page.click('button[type=submit]');

    await expect(page).toHaveURL('/dashboard');
    await expect(page.getByText('Welcome back')).toBeVisible();
  });

  test('shows error for invalid credentials', async ({ page }) => {
    await page.goto('/login');

    await page.fill('[name=email]', 'invalid@example.com');
    await page.fill('[name=password]', 'wrongpassword');
    await page.click('button[type=submit]');

    await expect(page.getByText('Invalid credentials')).toBeVisible();
  });

  test('register new user', async ({ page }) => {
    await page.goto('/register');

    await page.fill('[name=email]', 'newuser@example.com');
    await page.fill('[name=password]', 'securepassword123');
    await page.fill('[name=confirmPassword]', 'securepassword123');
    await page.click('button[type=submit]');

    await expect(page).toHaveURL('/dashboard');
  });

  test('logout', async ({ page }) => {
    await page.goto('/login');
    await page.fill('[name=email]', 'test@example.com');
    await page.fill('[name=password]', 'password123');
    await page.click('button[type=submit]');

    await page.click('[data-testid=user-menu]');
    await page.click('text=Sign out');

    await expect(page).toHaveURL('/');
  });
});
```

### Page Object Model

```typescript
// tests/e2e/pages/login.page.ts
import { Page, Locator } from '@playwright/test';

export class LoginPage {
  readonly page: Page;
  readonly emailInput: Locator;
  readonly passwordInput: Locator;
  readonly submitButton: Locator;
  readonly errorMessage: Locator;

  constructor(page: Page) {
    this.page = page;
    this.emailInput = page.locator('[name=email]');
    this.passwordInput = page.locator('[name=password]');
    this.submitButton = page.locator('button[type=submit]');
    this.errorMessage = page.locator('text=Invalid credentials');
  }

  async goto() {
    await this.page.goto('/login');
  }

  async login(email: string, password: string) {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
    await this.submitButton.click();
  }

  async getErrorMessage() {
    return this.errorMessage.textContent();
  }
}
```

```typescript
// tests/e2e/auth-pom.spec.ts
import { test, expect } from '@playwright/test';
import { LoginPage } from './pages/login.page';

test.describe('Authentication (POM)', () => {
  test('login successfully', async ({ page }) => {
    const loginPage = new LoginPage(page);
    
    await loginPage.goto();
    await loginPage.login('test@example.com', 'password123');
    
    await expect(page).toHaveURL('/dashboard');
  });

  test('shows error for invalid login', async ({ page }) => {
    const loginPage = new LoginPage(page);
    
    await loginPage.goto();
    await loginPage.login('invalid@example.com', 'wrongpassword');
    
    await expect(loginPage.getErrorMessage()).resolves.toBeDefined();
  });
});
```

---

## 📊 Test Scripts

```json
{
  "scripts": {
    "test": "vitest",
    "test:run": "vitest run",
    "test:coverage": "vitest run --coverage",
    "test:ui": "vitest --ui",
    "test:watch": "vitest watch",
    "test:e2e": "playwright test",
    "test:e2e:ui": "playwright test --ui",
    "test:e2e:headed": "playwright test --headed",
    "test:e2e:debug": "playwright test --debug",
    "test:all": "pnpm test:run && pnpm test:e2e",
    "check": "pnpm lint && pnpm typecheck && pnpm test:run && pnpm test:e2e"
  }
}
```

---

## ✅ Testing Checklist

### Unit Tests
- [x] Components render correctly
- [x] Props are handled properly
- [x] Events are triggered correctly
- [x] Hooks return expected values
- [x] Utilities work as expected

### Integration Tests
- [x] API calls work correctly
- [x] Database operations work
- [x] Authentication flows work
- [x] Error handling works

### E2E Tests
- [x] Critical user flows work
- [x] Authentication works
- [x] Dashboard works
- [x] Billing works
- [x] Mobile responsive

### Coverage
- [x] Lines: 80%+
- [x] Functions: 80%+
- [x] Branches: 80%+
- [x] Statements: 80%+

---

**Generated:** 2026-03-12  
**Author:** Antigravity Core AI
