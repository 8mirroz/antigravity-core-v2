import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { X, CheckCircle, AlertTriangle, XCircle, Info } from "lucide-react";
import { cn } from "@/lib/utils";

const toastVariants = cva(
  "flex items-start gap-3 w-full max-w-sm rounded-xl border p-4 shadow-lg backdrop-blur-glass transition-all duration-200",
  {
    variants: {
      variant: {
        default: "bg-[var(--ag-glass-bg)] border-[var(--ag-glass-border)] text-[var(--ag-text-primary)]",
        success: "bg-success/10 border-success/30 text-[var(--ag-text-primary)]",
        warning: "bg-warning/10 border-warning/30 text-[var(--ag-text-primary)]",
        danger:  "bg-danger/10  border-danger/30  text-[var(--ag-text-primary)]",
      },
    },
    defaultVariants: { variant: "default" },
  }
);

const icons = {
  default: Info,
  success: CheckCircle,
  warning: AlertTriangle,
  danger:  XCircle,
};

const iconColors = {
  default: "text-[var(--ag-color-primary)]",
  success: "text-success",
  warning: "text-warning",
  danger:  "text-danger",
};

export interface ToastProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof toastVariants> {
  message: string;
  onDismiss?: () => void;
}

export function Toast({ className, variant = "default", message, onDismiss, ...props }: ToastProps) {
  const Icon = icons[variant ?? "default"];
  return (
    <div className={cn(toastVariants({ variant }), className)} role="alert" {...props}>
      <Icon className={cn("h-5 w-5 shrink-0 mt-0.5", iconColors[variant ?? "default"])} />
      <p className="flex-1 text-sm leading-relaxed">{message}</p>
      {onDismiss && (
        <button
          onClick={onDismiss}
          className="shrink-0 text-[var(--ag-text-muted)] hover:text-[var(--ag-text-primary)] transition-colors"
          aria-label="Dismiss"
        >
          <X className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}

export function ToastContainer({ children }: { children: React.ReactNode }) {
  return (
    <div className="fixed bottom-4 right-4 z-[var(--ag-z-toast)] flex flex-col gap-2 items-end">
      {children}
    </div>
  );
}
