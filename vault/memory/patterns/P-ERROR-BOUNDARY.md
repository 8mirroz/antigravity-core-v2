---
created: 2026-04-08
type: pattern
name: P-ERROR-BOUNDARY
domain: architecture
hit_rate: 0.80
confidence: 0.85
source: session
task_types: [T3, T4, T2]
complexity_min: C2
tags: [pattern, architecture, react, error-handling, reliability]
validated: false
---

# Pattern: P-ERROR-BOUNDARY — Graceful Error Recovery System

> [!abstract] Summary
> **Domain:** Architecture
> **Min Complexity:** C2
> **Applicable Tasks:** T3 (Implement), T4 (Architect), T2 (Fix)
> **Validated:** ❌ Pending
> **Hit Rate:** 80%

## Trigger

**Signal:** Need to handle runtime errors gracefully without crashing the entire app
**Confidence Threshold:** 0.8

## Action

### Error Boundary Component

```tsx
import React from "react";
import { Card, Button } from "@/design/components";

interface ErrorBoundaryProps {
  children: React.ReactNode;
  fallback?: React.ReactNode;
  onError?: (error: Error, info: React.ErrorInfo) => void;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends React.Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = { hasError: false, error: null };

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error("ErrorBoundary caught:", error, info);
    this.props.onError?.(error, info);
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback || (
        <Card variant="outline" padding="lg" className="text-center">
          <h3 className="text-lg font-semibold text-danger mb-2">
            Something went wrong
          </h3>
          <p className="text-text-secondary mb-4">
            {this.state.error?.message || "An unexpected error occurred"}
          </p>
          <Button 
            variant="outline" 
            onClick={() => this.setState({ hasError: false, error: null })}
          >
            Try Again
          </Button>
        </Card>
      );
    }

    return this.props.children;
  }
}
```

### Usage with Granular Boundaries

```tsx
// App-level boundary (catch-all)
<ErrorBoundary onError={sendToMonitoring}>
  <App />
</ErrorBoundary>

// Component-level boundary (isolated failures)
<div className="grid grid-cols-3 gap-6">
  <ErrorBoundary fallback={<WidgetSkeleton />}>
    <AnalyticsWidget />
  </ErrorBoundary>
  <ErrorBoundary fallback={<WidgetSkeleton />}>
    <RecentActivityWidget />
  </ErrorBoundary>
  <ErrorBoundary fallback={<WidgetSkeleton />}>
    <QuickActionsWidget />
  </ErrorBoundary>
</div>
```

### Async Error Handler

```tsx
function useAsyncError() {
  const [error, setError] = React.useState<Error | null>(null);
  
  const safeAsync = React.useCallback(async <T,>(
    promise: Promise<T>
  ): Promise<T | null> => {
    try {
      return await promise;
    } catch (err) {
      setError(err as Error);
      return null;
    }
  }, []);
  
  return { error, safeAsync, clearError: () => setError(null) };
}
```

## Expected Outcome

Errors are caught at appropriate boundaries, users see friendly error messages, and developers get error reports.

## Evidence

### Where It Worked
- [[session-retro-dashboard-ui]] — Widget-level error boundaries
- [[session-retro-error-handling]] — App-level error boundary

### Where It Failed
- [[session-retro-hydration]] — SSR hydration errors not caught by client boundary

### Metrics
| Session | Success? | Tokens Saved | Time Saved |
|---------|----------|--------------|------------|
| dashboard-ui | ✅ | ~200 | 7 min |
| error-handling | ✅ | ~250 | 10 min |
| hydration | ❌ | ~30 | -15 min |

## Variations

| Variant | Context | Scope |
|---------|---------|-------|
| App-level | Root of app | Catches all runtime errors |
| Component-level | Individual widgets | Isolates failures |
| Route-level | Per-page | Shows error page |
| Async handler | Data fetching | Catches promise rejections |

## Related Patterns

- [[P-CVA-COMPONENT]] — Error state in components
- [[P-ZUSTAND-STORE]] — Error state in stores

## Validation Checklist

- [ ] Applied in 3+ sessions successfully
- [ ] Hit rate > 0.8
- [ ] No regressions caused
- [ ] Documented with examples
- [ ] Linked to relevant ADRs
- [ ] Error monitoring integration tested

## Evolution Log

| Date | Change | By |
|------|--------|----|
| 2026-04-08 | Initial pattern from session retros | agent |
