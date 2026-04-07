import * as React from "react";
import { cn } from "@/lib/utils";

interface SkeletonProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: "line" | "circle" | "block";
  width?: string;
  height?: string;
}

export function Skeleton({ className, variant = "line", width, height, style, ...props }: SkeletonProps) {
  return (
    <div
      className={cn(
        "animate-pulse bg-[var(--ag-bg-elevated)] rounded-md",
        variant === "circle" && "rounded-full",
        variant === "block" && "rounded-xl",
        className
      )}
      style={{ width, height, ...style }}
      aria-hidden="true"
      {...props}
    />
  );
}

export function SkeletonCard() {
  return (
    <div className="rounded-xl border border-[var(--ag-border)] bg-[var(--ag-bg-surface)] p-6 space-y-4">
      <div className="flex items-center gap-3">
        <Skeleton variant="circle" width="40px" height="40px" />
        <div className="flex-1 space-y-2">
          <Skeleton height="16px" width="60%" />
          <Skeleton height="12px" width="40%" />
        </div>
      </div>
      <Skeleton height="12px" />
      <Skeleton height="12px" width="85%" />
      <Skeleton height="12px" width="70%" />
    </div>
  );
}

export function SkeletonTable({ rows = 5 }: { rows?: number }) {
  return (
    <div className="space-y-2">
      <Skeleton height="40px" className="rounded-lg" />
      {Array.from({ length: rows }).map((_, i) => (
        <Skeleton key={i} height="52px" className="rounded-lg" />
      ))}
    </div>
  );
}
