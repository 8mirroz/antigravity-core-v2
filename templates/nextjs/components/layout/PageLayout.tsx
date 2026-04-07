import * as React from "react";
import { cn } from "@/lib/utils";

interface PageLayoutProps {
  children: React.ReactNode;
  className?: string;
  maxWidth?: "sm" | "md" | "lg" | "xl" | "2xl" | "full";
}

const maxWidthMap = {
  sm:   "max-w-screen-sm",
  md:   "max-w-screen-md",
  lg:   "max-w-screen-lg",
  xl:   "max-w-screen-xl",
  "2xl":"max-w-screen-2xl",
  full: "max-w-full",
};

export function PageLayout({ children, className, maxWidth = "xl" }: PageLayoutProps) {
  return (
    <div className="min-h-screen bg-bg-base text-text-primary font-sans">
      <main className={cn("mx-auto px-4 py-8 sm:px-6 lg:px-8", maxWidthMap[maxWidth], className)}>
        {children}
      </main>
    </div>
  );
}
