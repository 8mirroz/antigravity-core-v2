/**
 * Antigravity Component Templates v1.0
 * Premium React components with CVA variants + forwardRef + asChild.
 * Requires: class-variance-authority, clsx, tailwind-merge, @radix-ui/react-slot
 */

import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { Slot } from "@radix-ui/react-slot";
import { cn } from "@/lib/utils";

/* ═══════════════════════════════════════════════════════════════════════ */
/* cn() Utility (if not already in your project)                          */
/* ═══════════════════════════════════════════════════════════════════════ */
// Install: clsx tailwind-merge
// import { clsx, type ClassValue } from "clsx";
// import { twMerge } from "tailwind-merge";
// export function cn(...inputs: ClassValue[]) {
//   return twMerge(clsx(inputs));
// }

/* ═══════════════════════════════════════════════════════════════════════ */
/* Button                                                                 */
/* ═══════════════════════════════════════════════════════════════════════ */
const buttonVariants = cva(
  "inline-flex items-center justify-center whitespace-nowrap rounded-lg text-sm font-medium ag-focus-ring ag-transition disabled:pointer-events-none disabled:opacity-50 select-none",
  {
    variants: {
      variant: {
        default:
          "bg-primary text-white hover:bg-primary/90 shadow-sm",
        secondary:
          "bg-secondary text-white hover:bg-secondary/90 shadow-sm",
        accent:
          "bg-accent text-white hover:bg-accent/90 shadow-sm",
        outline:
          "border border-border bg-transparent hover:bg-glass-subtle hover:border-border-strong",
        ghost:
          "hover:bg-glass-subtle",
        link: "text-primary underline-offset-4 hover:underline",
        glass:
          "ag-glass text-primary hover:bg-glass-strong ag-hover-lift",
        gradient:
          "bg-gradient-primary text-white hover:opacity-90 shadow-md ag-hover-scale",
        danger:
          "bg-danger text-white hover:bg-danger/90 shadow-sm",
        success:
          "bg-success text-white hover:bg-success/90 shadow-sm",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 rounded-md px-3 text-xs",
        lg: "h-12 rounded-lg px-8 text-base",
        xl: "h-14 rounded-xl px-10 text-lg",
        icon: "h-10 w-10",
        "icon-sm": "h-8 w-8",
        "icon-lg": "h-12 w-12",
      },
      rounded: {
        default: "rounded-lg",
        md: "rounded-md",
        full: "rounded-full",
      },
      loading: {
        true: "relative text-transparent",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
      rounded: "default",
      loading: false,
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean;
  loading?: boolean;
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  (
    { className, variant, size, rounded, loading, asChild = false, ...props },
    ref
  ) => {
    const Comp = asChild ? Slot : "button";
    return (
      <Comp
        className={cn(buttonVariants({ variant, size, rounded, loading, className }))}
        ref={ref}
        disabled={loading || props.disabled}
        {...props}
      >
        {props.children}
        {loading && (
          <span className="absolute inset-0 flex items-center justify-center">
            <svg
              className="animate-spin h-4 w-4 text-current"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
              />
            </svg>
          </span>
        )}
      </Comp>
    );
  }
);
Button.displayName = "Button";

export { Button, buttonVariants };

/* ═══════════════════════════════════════════════════════════════════════ */
/* Card                                                                   */
/* ═══════════════════════════════════════════════════════════════════════ */
const cardVariants = cva(
  "rounded-xl border ag-transition",
  {
    variants: {
      variant: {
        default:
          "bg-bg-surface border-border shadow-md",
        glass:
          "ag-glass shadow-lg ag-hover-lift",
        liquid:
          "ag-liquid shadow-lg ag-hover-lift",
        elevated:
          "bg-bg-elevated border-border shadow-xl",
        outline:
          "bg-transparent border-border-strong",
        holographic:
          "ag-holographic ag-hover-lift",
        gradient:
          "border-0 bg-gradient-primary text-white shadow-xl",
        mesh:
          "ag-mesh-animated border-border",
        animated:
          "ag-border-animated ag-hover-lift",
      },
      padding: {
        none: "",
        sm: "p-4",
        md: "p-6",
        lg: "p-8",
        xl: "p-10",
      },
      hover: {
        lift: "ag-hover-lift",
        scale: "ag-hover-scale",
        glow: "ag-hover-glow",
        none: "",
      },
      interactive: {
        true: "cursor-pointer",
        false: "",
      },
    },
    defaultVariants: {
      variant: "default",
      padding: "md",
      hover: "none",
      interactive: false,
    },
  }
);

export interface CardProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof cardVariants> {
  asChild?: boolean;
}

const Card = React.forwardRef<HTMLDivElement, CardProps>(
  ({ className, variant, padding, hover, interactive, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "div";
    return (
      <Comp
        className={cn(cardVariants({ variant, padding, hover, interactive, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Card.displayName = "Card";

// Card sub-components
const CardHeader = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
  <div
    ref={ref}
    className={cn("flex flex-col space-y-2 mb-4", className)}
    {...props}
  />
));
CardHeader.displayName = "CardHeader";

const CardTitle = React.forwardRef<
  HTMLParagraphElement,
  React.HTMLAttributes<HTMLHeadingElement>
>(({ className, ...props }, ref) => (
  <h3
    ref={ref}
    className={cn(
      "text-xl font-semibold leading-tight tracking-tight",
      className
    )}
    {...props}
  />
));
CardTitle.displayName = "CardTitle";

const CardDescription = React.forwardRef<
  HTMLParagraphElement,
  React.HTMLAttributes<HTMLParagraphElement>
>(({ className, ...props }, ref) => (
  <p
    ref={ref}
    className={cn("text-sm text-text-secondary", className)}
    {...props}
  />
));
CardDescription.displayName = "CardDescription";

const CardContent = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
  <div ref={ref} className={cn("", className)} {...props} />
));
CardContent.displayName = "CardContent";

const CardFooter = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement>
>(({ className, ...props }, ref) => (
  <div
    ref={ref}
    className={cn("flex items-center pt-4 mt-4 border-t border-border", className)}
    {...props}
  />
));
CardFooter.displayName = "CardFooter";

export {
  Card,
  CardHeader,
  CardFooter,
  CardTitle,
  CardDescription,
  CardContent,
  cardVariants,
};

/* ═══════════════════════════════════════════════════════════════════════ */
/* Input                                                                  */
/* ═══════════════════════════════════════════════════════════════════════ */
const inputVariants = cva(
  "flex w-full rounded-lg border bg-bg-surface text-text-primary placeholder:text-text-muted ag-focus-ring ag-transition disabled:cursor-not-allowed disabled:opacity-50",
  {
    variants: {
      variant: {
        default: "border-border focus:border-primary focus:ring-2 focus:ring-primary/20",
        glass: "ag-glass focus:border-primary",
        filled: "border-0 bg-bg-elevated focus:bg-bg-surface focus:ring-2 focus:ring-primary/20",
        flush: "border-0 border-b border-border rounded-none focus:border-primary focus:ring-0",
        error: "border-danger focus:border-danger focus:ring-2 focus:ring-danger/20",
      },
      size: {
        sm: "h-9 px-3 text-sm",
        md: "h-10 px-4 text-base",
        lg: "h-12 px-5 text-lg",
      },
      withIcon: {
        left: "pl-10",
        right: "pr-10",
        none: "",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "md",
      withIcon: "none",
    },
  }
);

export interface InputProps
  extends Omit<React.InputHTMLAttributes<HTMLInputElement>, "size">,
    VariantProps<typeof inputVariants> {}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, variant, size, withIcon, type, ...props }, ref) => {
    return (
      <input
        type={type}
        className={cn(inputVariants({ variant, size, withIcon, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Input.displayName = "Input";

export { Input, inputVariants };

/* ═══════════════════════════════════════════════════════════════════════ */
/* Badge                                                                  */
/* ═══════════════════════════════════════════════════════════════════════ */
const badgeVariants = cva(
  "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ag-transition",
  {
    variants: {
      variant: {
        default:
          "border-transparent bg-primary text-white",
        secondary:
          "border-transparent bg-secondary text-white",
        outline:
          "border-border text-text-primary",
        success:
          "border-transparent bg-success/15 text-success",
        warning:
          "border-transparent bg-warning/15 text-warning",
        danger:
          "border-transparent bg-danger/15 text-danger",
        info:
          "border-transparent bg-info/15 text-info",
        glass:
          "ag-glass text-text-primary",
        gradient:
          "border-0 bg-gradient-primary text-white",
      },
      size: {
        sm: "px-2 py-0 text-[10px]",
        md: "px-2.5 py-0.5 text-xs",
        lg: "px-3 py-1 text-sm",
      },
      dot: {
        true: "gap-1.5",
        false: "",
      },
      pulse: {
        true: "relative",
        false: "",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "md",
      dot: false,
      pulse: false,
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, size, dot, pulse, children, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant, size, dot, pulse, className }))} {...props}>
      {dot && (
        <span
          className={cn(
            "h-1.5 w-1.5 rounded-full",
            variant === "success" && "bg-success",
            variant === "warning" && "bg-warning",
            variant === "danger" && "bg-danger",
            variant === "info" && "bg-info",
            variant === "default" && "bg-primary",
            pulse && "ag-pulse-ring"
          )}
        />
      )}
      {children}
    </div>
  );
}

export { Badge, badgeVariants };

/* ═══════════════════════════════════════════════════════════════════════ */
/* Avatar                                                                 */
/* ═══════════════════════════════════════════════════════════════════════ */
const avatarVariants = cva(
  "relative flex shrink-0 overflow-hidden rounded-full ag-transition",
  {
    variants: {
      size: {
        xs: "h-6 w-6 text-xs",
        sm: "h-8 w-8 text-sm",
        md: "h-10 w-10 text-base",
        lg: "h-12 w-12 text-lg",
        xl: "h-16 w-16 text-xl",
        "2xl": "h-20 w-20 text-2xl",
      },
      ring: {
        none: "",
        primary: "ag-avatar-ring",
        success: "ring-2 ring-success ring-offset-2 ring-offset-bg-base",
        warning: "ring-2 ring-warning ring-offset-2 ring-offset-bg-base",
        danger: "ring-2 ring-danger ring-offset-2 ring-offset-bg-base",
      },
      status: {
        none: "",
        online: "ag-status",
        offline: "ag-status ag-status--offline",
        busy: "ag-status ag-status--busy",
      },
    },
    defaultVariants: {
      size: "md",
      ring: "none",
      status: "none",
    },
  }
);

export interface AvatarProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof avatarVariants> {
  src?: string;
  alt?: string;
  fallback?: string;
}

const Avatar = React.forwardRef<HTMLDivElement, AvatarProps>(
  ({ className, size, ring, status, src, alt, fallback, ...props }, ref) => {
    return (
      <div
        className={cn(avatarVariants({ size, ring, status, className }))}
        ref={ref}
        {...props}
      >
        {src ? (
          <img
            src={src}
            alt={alt}
            className="aspect-square h-full w-full object-cover"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center bg-bg-elevated text-text-muted font-medium">
            {fallback || "?"}
          </div>
        )}
      </div>
    );
  }
);
Avatar.displayName = "Avatar";

export { Avatar, avatarVariants };

/* ═══════════════════════════════════════════════════════════════════════ */
/* Skeleton (Loading Placeholder)                                         */
/* ═══════════════════════════════════════════════════════════════════════ */
const skeletonVariants = cva(
  "ag-skeleton animate-skeleton",
  {
    variants: {
      shape: {
        rect: "rounded-md",
        circle: "ag-skeleton-circle",
        text: "ag-skeleton-text",
      },
      size: {
        sm: "h-4",
        md: "h-6",
        lg: "h-8",
        xl: "h-10",
      },
    },
    defaultVariants: {
      shape: "rect",
      size: "md",
    },
  }
);

export interface SkeletonProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof skeletonVariants> {}

const Skeleton = React.forwardRef<HTMLDivElement, SkeletonProps>(
  ({ className, shape, size, ...props }, ref) => {
    return (
      <div
        className={cn(skeletonVariants({ shape, size, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Skeleton.displayName = "Skeleton";

export { Skeleton, skeletonVariants };

/* ═══════════════════════════════════════════════════════════════════════ */
/* Separator                                                              */
/* ═══════════════════════════════════════════════════════════════════════ */
const separatorVariants = cva(
  "shrink-0 border-0 bg-border",
  {
    variants: {
      orientation: {
        horizontal: "h-[1px] w-full",
        vertical: "h-full w-[1px]",
      },
      variant: {
        solid: "",
        gradient: "bg-gradient-to-r from-transparent via-border-strong to-transparent",
      },
    },
    defaultVariants: {
      orientation: "horizontal",
      variant: "solid",
    },
  }
);

export interface SeparatorProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof separatorVariants> {}

const Separator = React.forwardRef<HTMLDivElement, SeparatorProps>(
  ({ className, orientation, variant, ...props }, ref) => (
    <div
      ref={ref}
      className={cn(separatorVariants({ orientation, variant, className }))}
      role="separator"
      {...props}
    />
  )
);
Separator.displayName = "Separator";

export { Separator, separatorVariants };
