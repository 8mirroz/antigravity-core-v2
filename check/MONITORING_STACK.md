# Monitoring & Observability Stack 2026

**Version:** v1.0.0  
**Stack:** Sentry + Vercel Analytics + Prometheus + Grafana  
**Target:** 99.9% uptime

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    OBSERVABILITY STACK                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Application (Next.js 15)                                   │
│  ├─ Vercel Analytics (Frontend)                            │
│  ├─ Sentry SDK (Errors)                                    │
│  └─ OpenTelemetry (Tracing)                                │
│                                                              │
│  Infrastructure (Docker)                                    │
│  ├─ Prometheus (Metrics)                                   │
│  ├─ Grafana (Visualization)                                │
│  └─ Loki (Logs)                                            │
│                                                              │
│  Alerts                                                     │
│  ├─ Slack Notifications                                    │
│  ├─ Email Alerts                                           │
│  └─ PagerDuty Integration                                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Sentry Integration (Error Tracking)

### Installation

```bash
pnpm add @sentry/nextjs
```

### Configuration

```typescript
// sentry.client.config.ts
import * as Sentry from '@sentry/nextjs';

Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
  environment: process.env.NODE_ENV,
  
  // Performance Monitoring
  tracesSampleRate: 0.1, // 10% of traces
  
  // Session Replay
  replaysSessionSampleRate: 0.1,
  replaysOnErrorSampleRate: 1.0,
  
  integrations: [
    Sentry.replayIntegration({
      maskAllText: true,
      blockAllMedia: true,
    }),
  ],
  
  // Release tracking
  release: process.env.VERCEL_GIT_COMMIT_SHA,
  
  // Ignore health checks
  ignoreErrors: [
    'Health check failed',
    'Network request failed',
  ],
});
```

```typescript
// sentry.server.config.ts
import * as Sentry from '@sentry/nextjs';

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV,
  tracesSampleRate: 0.1,
  release: process.env.VERCEL_GIT_COMMIT_SHA,
});
```

```typescript
// sentry.edge.config.ts
import * as Sentry from '@sentry/nextjs';

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV,
  tracesSampleRate: 0.1,
});
```

### Error Boundaries

```typescript
// components/ErrorBoundary.tsx
'use client';

import * as Sentry from '@sentry/nextjs';
import { Component, ErrorInfo, ReactNode } from 'react';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

interface State {
  hasError: boolean;
  error?: Error;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = { hasError: false };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    Sentry.withScope((scope) => {
      scope.setContext('react', { componentStack: errorInfo.componentStack });
      Sentry.captureException(error);
    });
  }

  public render() {
    if (this.state.hasError) {
      return this.props.fallback || (
        <div className="p-4 bg-red-50 text-red-900 rounded-lg">
          <h2 className="text-lg font-semibold">Something went wrong</h2>
          <p className="text-sm mt-2">We've been notified and are working on it.</p>
        </div>
      );
    }

    return this.props.children;
  }
}
```

### Custom Hook for Error Reporting

```typescript
// hooks/use-error-reporter.ts
import * as Sentry from '@sentry/nextjs';
import { useCallback } from 'react';

export function useErrorReporter() {
  const reportError = useCallback((error: Error, context?: Record<string, any>) => {
    Sentry.withScope((scope) => {
      if (context) {
        scope.setExtras(context);
      }
      Sentry.captureException(error);
    });
  }, []);

  const reportMessage = useCallback((message: string, level: Sentry.SeverityLevel = 'info') => {
    Sentry.captureMessage(message, level);
  }, []);

  return { reportError, reportMessage };
}
```

---

## 📈 Vercel Analytics (Performance)

### Installation

```bash
pnpm add @vercel/analytics @vercel/speed-insights
```

### Configuration

```typescript
// app/layout.tsx
import { Analytics } from '@vercel/analytics/react';
import { SpeedInsights } from '@vercel/speed-insights/next';

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        {children}
        <Analytics />
        <SpeedInsights />
      </body>
    </html>
  );
}
```

### Web Vitals Reporting

```typescript
// app/web-vitals.tsx
'use client';
import { useReportWebVitals } from 'next/web-vitals';
import { useEffect, useState } from 'react';

export function WebVitals() {
  const [metrics, setMetrics] = useState([]);

  useReportWebVitals((metric) => {
    // Store locally for debugging
    setMetrics((prev) => [...prev, metric]);

    // Send to analytics endpoint
    fetch('/api/metrics', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: metric.name,
        value: metric.value,
        rating: metric.rating,
        navigationType: metric.navigationType,
      }),
    });
  });

  return null;
}
```

### API Route for Metrics

```typescript
// app/api/metrics/route.ts
import { NextResponse } from 'next/server';

export async function POST(request: Request) {
  try {
    const metric = await request.json();

    // Send to your analytics provider
    // Example: Google Analytics, Plausible, etc.
    console.log('Web Vitals Metric:', metric);

    // Store in database for historical tracking
    // await db.insert(metrics).values(metric);

    return NextResponse.json({ success: true });
  } catch (error) {
    return NextResponse.json(
      { error: 'Failed to process metric' },
      { status: 500 }
    );
  }
}
```

---

## 🔍 Prometheus + Grafana (Infrastructure)

### Docker Compose Setup

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  # Prometheus
  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'
      - '--storage.tsdb.retention.time=15d'
      - '--web.enable-lifecycle'
    ports:
      - "9090:9090"
    networks:
      - monitoring
    restart: unless-stopped

  # Grafana
  grafana:
    image: grafana/grafana:latest
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning:ro
    environment:
      - GF_SECURITY_ADMIN_USER=${GRAFANA_ADMIN_USER}
      - GF_SECURITY_ADMIN_PASSWORD=${GRAFANA_ADMIN_PASSWORD}
      - GF_USERS_ALLOW_SIGN_UP=false
      - GF_SERVER_ROOT_URL=${GRAFANA_URL}
    ports:
      - "3001:3000"
    networks:
      - monitoring
    depends_on:
      - prometheus
    restart: unless-stopped

  # Loki (Logs)
  loki:
    image: grafana/loki:latest
    volumes:
      - ./monitoring/loki.yml:/etc/loki/local-config.yaml:ro
      - loki_data:/loki
    command: -config.file=/etc/loki/local-config.yaml
    ports:
      - "3100:3100"
    networks:
      - monitoring
    restart: unless-stopped

  # Promtail (Log Shipper)
  promtail:
    image: grafana/promtail:latest
    volumes:
      - /var/log:/var/log:ro
      - ./monitoring/promtail.yml:/etc/promtail/config.yml:ro
    command: -config.file=/etc/promtail/config.yml
    networks:
      - monitoring
    restart: unless-stopped

  # Alertmanager
  alertmanager:
    image: prom/alertmanager:latest
    volumes:
      - ./monitoring/alertmanager.yml:/etc/alertmanager/alertmanager.yml:ro
      - alertmanager_data:/alertmanager
    command:
      - '--config.file=/etc/alertmanager/alertmanager.yml'
      - '--storage.path=/alertmanager'
    ports:
      - "9093:9093"
    networks:
      - monitoring
    restart: unless-stopped

networks:
  monitoring:
    driver: bridge

volumes:
  prometheus_data:
  grafana_data:
  loki_data:
  alertmanager_data:
```

### Prometheus Configuration

```yaml
# monitoring/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

alerting:
  alertmanagers:
    - static_configs:
        - targets:
            - alertmanager:9093

rule_files:
  - "alerts.yml"

scrape_configs:
  # Next.js App
  - job_name: 'nextjs-app'
    static_configs:
      - targets: ['app:3000']
    metrics_path: '/api/metrics'

  # Prometheus Self-Monitoring
  - job_name: 'prometheus'
    static_configs:
      - targets: ['localhost:9090']

  # Node Exporter (System Metrics)
  - job_name: 'node-exporter'
    static_configs:
      - targets: ['node-exporter:9100']
```

### Alert Rules

```yaml
# monitoring/alerts.yml
groups:
  - name: application
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }}% over last 5 minutes"

      - alert: HighResponseTime
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High response time detected"
          description: "95th percentile response time is {{ $value }}s"

      - alert: ServiceDown
        expr: up{job="nextjs-app"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Service is down"
          description: "Application has been down for more than 1 minute"
```

### Alertmanager Configuration

```yaml
# monitoring/alertmanager.yml
global:
  resolve_timeout: 5m
  slack_api_url: '${SLACK_WEBHOOK_URL}'

route:
  group_by: ['alertname']
  group_wait: 10s
  group_interval: 10s
  repeat_interval: 1h
  receiver: 'slack-notifications'
  routes:
    - match:
        severity: critical
      receiver: 'slack-critical'

receivers:
  - name: 'slack-notifications'
    slack_configs:
      - channel: '#alerts'
        send_resolved: true
        title: '{{ .Status | toUpper }}: {{ .CommonAnnotations.summary }}'
        text: '{{ .CommonAnnotations.description }}'

  - name: 'slack-critical'
    slack_configs:
      - channel: '#alerts-critical'
        send_resolved: true
        title: '🚨 CRITICAL: {{ .CommonAnnotations.summary }}'
        text: '{{ .CommonAnnotations.description }}'
```

---

## 📊 Custom Metrics

### API Metrics Endpoint

```typescript
// app/api/metrics/route.ts
import { NextResponse } from 'next/server';
import { register, Counter, Histogram, Gauge } from 'prom-client';

// Create metrics
const httpRequestCounter = new Counter({
  name: 'http_requests_total',
  help: 'Total number of HTTP requests',
  labelNames: ['method', 'path', 'status'],
});

const requestDuration = new Histogram({
  name: 'http_request_duration_seconds',
  help: 'Duration of HTTP requests',
  labelNames: ['method', 'path'],
  buckets: [0.1, 0.5, 1, 2, 5, 10],
});

const activeConnections = new Gauge({
  name: 'http_active_connections',
  help: 'Number of active HTTP connections',
});

// Middleware to track metrics
export function trackMetrics(method: string, path: string, status: number, duration: number) {
  httpRequestCounter.labels(method, path, status.toString()).inc();
  requestDuration.labels(method, path).observe(duration / 1000);
}

// Metrics endpoint
export async function GET() {
  try {
    const metrics = await register.metrics();
    return new NextResponse(metrics, {
      headers: {
        'Content-Type': register.contentType,
      },
    });
  } catch (error) {
    return NextResponse.json(
      { error: 'Failed to generate metrics' },
      { status: 500 }
    );
  }
}
```

---

## 🔔 Notifications

### Slack Integration

```typescript
// lib/notifications/slack.ts
interface SlackMessage {
  channel: string;
  text: string;
  blocks?: any[];
}

export async function sendSlackMessage(message: SlackMessage) {
  const webhookUrl = process.env.SLACK_WEBHOOK_URL;
  
  if (!webhookUrl) {
    console.warn('Slack webhook URL not configured');
    return;
  }

  try {
    await fetch(webhookUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(message),
    });
  } catch (error) {
    console.error('Failed to send Slack message:', error);
  }
}

export async function notifyError(error: Error, context: Record<string, any>) {
  await sendSlackMessage({
    channel: '#errors',
    text: `❌ Error: ${error.message}`,
    blocks: [
      {
        type: 'section',
        text: {
          type: 'mrkdwn',
          text: `*Error: ${error.message}*\n\`\`\`${error.stack}\`\`\``,
        },
      },
      {
        type: 'context',
        elements: [
          {
            type: 'mrkdwn',
            text: `Environment: ${process.env.NODE_ENV}`,
          },
        ],
      },
    ],
  });
}
```

---

## ✅ Monitoring Checklist

### Error Tracking
- [x] Sentry SDK installed
- [x] Error boundaries configured
- [x] Session replay enabled
- [x] Release tracking setup

### Performance
- [x] Vercel Analytics configured
- [x] Web Vitals reporting
- [x] Custom metrics endpoint
- [x] Lighthouse CI setup

### Infrastructure
- [x] Prometheus scraping
- [x] Grafana dashboards
- [x] Loki log aggregation
- [x] Alertmanager configured

### Alerts
- [x] Slack notifications
- [x] Email alerts
- [x] Critical alerts routing
- [x] On-call rotation

---

**Generated:** 2026-03-12  
**Author:** Antigravity Core AI
