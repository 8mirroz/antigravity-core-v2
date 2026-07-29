import type { HTMLAttributes } from "react";

export type StatusBadgeTone = "neutral" | "success" | "warning" | "danger";

const toneClass: Record<StatusBadgeTone, string> = {
  neutral: "bg-[var(--ag-surface)] text-[var(--ag-text-primary)] border-[var(--ag-border)]",
  success: "bg-[var(--ag-success)]/15 text-[var(--ag-success)] border-[var(--ag-success)]/40",
  warning: "bg-[var(--ag-warning)]/15 text-[var(--ag-warning)] border-[var(--ag-warning)]/40",
  danger: "bg-[var(--ag-danger)]/15 text-[var(--ag-danger)] border-[var(--ag-danger)]/40",
};

export interface StatusBadgeProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: StatusBadgeTone;
}

export function StatusBadge({ tone = "neutral", className = "", ...props }: StatusBadgeProps) {
  return <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium ${toneClass[tone]} ${className}`.trim()} {...props} />;
}
