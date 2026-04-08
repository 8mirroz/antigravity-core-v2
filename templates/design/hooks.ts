/**
 * Antigravity React Hooks v1.0
 * Essential hooks for responsive design, performance, and UX.
 */

import { useState, useEffect, useRef, useCallback, useMemo } from "react";

/* ═══════════════════════════════════════════════════════════════════════ */
/* useMediaQuery                                                            */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Responsive hook: returns true if the media query matches.
 * Example: `const isMobile = useMediaQuery("(max-width: 768px)")`
 */
export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(false);

  useEffect(() => {
    const media = window.matchMedia(query);
    if (media.matches !== matches) {
      setMatches(media.matches);
    }

    // Use addEventListener for modern browsers
    const listener = (e: MediaQueryListEvent) => setMatches(e.matches);
    media.addEventListener("change", listener);

    return () => media.removeEventListener("change", listener);
  }, [query, matches]);

  return matches;
}

// Convenience hooks
export function useIsMobile(breakpoint = 768): boolean {
  return useMediaQuery(`(max-width: ${breakpoint - 1}px)`);
}

export function useIsTablet(): boolean {
  return useMediaQuery("(min-width: 768px) and (max-width: 1023px)");
}

export function useIsDesktop(): boolean {
  return useMediaQuery("(min-width: 1024px)");
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useIntersectionObserver                                                */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Intersection Observer hook with callback ref pattern.
 * Returns a ref to attach to the target element + visibility state.
 *
 * Example:
 * ```tsx
 * const [ref, isVisible] = useIntersectionObserver({ threshold: 0.1 });
 * return <div ref={ref}>{isVisible && <AnimatedComponent />}</div>;
 * ```
 */
export function useIntersectionObserver(
  options: IntersectionObserverInit = { threshold: 0 }
): [React.RefCallback<HTMLElement>, boolean, IntersectionObserverEntry | null] {
  const [entry, setEntry] = useState<IntersectionObserverEntry | null>(null);
  const observerRef = useRef<IntersectionObserver | null>(null);
  const elementRef = useRef<HTMLElement | null>(null);

  const cleanup = useCallback(() => {
    if (observerRef.current) {
      observerRef.current.disconnect();
      observerRef.current = null;
    }
  }, []);

  const ref = useCallback(
    (node: HTMLElement | null) => {
      cleanup();

      if (!node) {
        elementRef.current = null;
        return;
      }

      elementRef.current = node;

      observerRef.current = new IntersectionObserver(
        ([entry]) => setEntry(entry),
        options
      );

      observerRef.current.observe(node);
    },
    [options, cleanup]
  );

  useEffect(() => {
    return cleanup;
  }, [cleanup]);

  return [ref, entry?.isIntersecting ?? false, entry];
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useLocalStorage                                                        */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Persistent state with localStorage.
 * Supports SSR-safe initialization and JSON serialization.
 *
 * Example:
 * ```tsx
 * const [theme, setTheme] = useLocalStorage("theme", "dark");
 * ```
 */
export function useLocalStorage<T>(
  key: string,
  initialValue: T
): [T, (value: T | ((prev: T) => T)) => void, () => void] {
  const [storedValue, setStoredValue] = useState<T>(() => {
    if (typeof window === "undefined") {
      return initialValue;
    }

    try {
      const item = window.localStorage.getItem(key);
      return item ? (JSON.parse(item) as T) : initialValue;
    } catch {
      console.warn(`Failed to read localStorage key "${key}"`);
      return initialValue;
    }
  });

  const setValue = useCallback(
    (value: T | ((prev: T) => T)) => {
      try {
        const valueToStore =
          value instanceof Function ? value(storedValue) : value;
        setStoredValue(valueToStore);

        if (typeof window !== "undefined") {
          window.localStorage.setItem(key, JSON.stringify(valueToStore));
          // Dispatch custom event for cross-tab sync
          window.dispatchEvent(
            new CustomEvent("local-storage", {
              detail: { key, value: valueToStore },
            })
          );
        }
      } catch (error) {
        console.warn(`Failed to set localStorage key "${key}"`, error);
      }
    },
    [key, storedValue]
  );

  const removeValue = useCallback(() => {
    try {
      setStoredValue(initialValue);
      if (typeof window !== "undefined") {
        window.localStorage.removeItem(key);
      }
    } catch (error) {
      console.warn(`Failed to remove localStorage key "${key}"`, error);
    }
  }, [key, initialValue]);

  return [storedValue, setValue, removeValue];
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* usePrefersReducedMotion                                                */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Accessibility hook: returns true if user prefers reduced motion.
 * Use to disable animations for accessibility.
 *
 * Example:
 * ```tsx
 * const prefersReducedMotion = usePrefersReducedMotion();
 * return <div className={prefersReducedMotion ? "" : "animate-fade-up"} />;
 * ```
 */
export function usePrefersReducedMotion(): boolean {
  const [prefersReducedMotion, setPrefersReducedMotion] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined") return;

    const mediaQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    setPrefersReducedMotion(mediaQuery.matches);

    const listener = (e: MediaQueryListEvent) =>
      setPrefersReducedMotion(e.matches);
    mediaQuery.addEventListener("change", listener);

    return () => mediaQuery.removeEventListener("change", listener);
  }, []);

  return prefersReducedMotion;
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useTheme                                                               */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Theme management hook (dark/light/high-contrast).
 * Persists to localStorage and respects system preference.
 *
 * Example:
 * ```tsx
 * const { theme, setTheme, toggleTheme } = useTheme();
 * ```
 */
export type Theme = "dark" | "light" | "high-contrast" | "system";

export function useTheme() {
  const [theme, setThemeState] = useLocalStorage<Theme>(
    "ag-theme",
    "dark"
  );

  const resolvedTheme = useMemo(() => {
    if (theme === "system") {
      if (typeof window === "undefined") return "dark";
      return window.matchMedia("(prefers-color-scheme: light)").matches
        ? "light"
        : "dark";
    }
    return theme;
  }, [theme]);

  const setTheme = useCallback(
    (newTheme: Theme) => {
      setThemeState(newTheme);
      if (typeof window !== "undefined") {
        document.documentElement.setAttribute("data-theme", newTheme);
      }
    },
    [setThemeState]
  );

  const toggleTheme = useCallback(() => {
    setTheme(resolvedTheme === "dark" ? "light" : "dark");
  }, [resolvedTheme, setTheme]);

  // Apply theme on mount
  useEffect(() => {
    if (typeof window !== "undefined") {
      document.documentElement.setAttribute("data-theme", theme);
    }
  }, [theme]);

  return { theme: resolvedTheme, setTheme, toggleTheme, rawTheme: theme };
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useCopyToClipboard                                                     */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Copy text to clipboard with auto-reset feedback state.
 *
 * Example:
 * ```tsx
 * const [copied, copy] = useCopyToClipboard();
 * return <button onClick={() => copy("text")}>{copied ? "Copied!" : "Copy"}</button>;
 * ```
 */
export function useCopyToClipboard(
  resetDelay = 2000
): [boolean, (text: string) => Promise<boolean>] {
  const [hasCopied, setHasCopied] = useState(false);

  const copy = useCallback(
    async (text: string): Promise<boolean> => {
      if (typeof window === "undefined") return false;

      try {
        await navigator.clipboard.writeText(text);
        setHasCopied(true);

        setTimeout(() => setHasCopied(false), resetDelay);
        return true;
      } catch (error) {
        console.error("Failed to copy to clipboard:", error);
        return false;
      }
    },
    [resetDelay]
  );

  return [hasCopied, copy];
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useKeyboardShortcut                                                    */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Register global keyboard shortcuts.
 *
 * Example:
 * ```tsx
 * useKeyboardShortcut("k", () => setOpen(true), { meta: true });
 * ```
 */
export interface KeyboardShortcutOptions {
  ctrl?: boolean;
  meta?: boolean;
  shift?: boolean;
  alt?: boolean;
  preventDefault?: boolean;
  enabled?: boolean;
}

export function useKeyboardShortcut(
  key: string,
  callback: (e: KeyboardEvent) => void,
  options: KeyboardShortcutOptions = {}
) {
  const {
    ctrl = false,
    meta = false,
    shift = false,
    alt = false,
    preventDefault = true,
    enabled = true,
  } = options;

  useEffect(() => {
    if (!enabled) return;

    const handler = (e: KeyboardEvent) => {
      const isMatch =
        e.key.toLowerCase() === key.toLowerCase() &&
        (!ctrl || e.ctrlKey) &&
        (!meta || e.metaKey) &&
        (!shift || e.shiftKey) &&
        (!alt || e.altKey);

      if (isMatch) {
        if (preventDefault) e.preventDefault();
        callback(e);
      }
    };

    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [key, callback, ctrl, meta, shift, alt, preventDefault, enabled]);
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useDebounce                                                            */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Debounce a value by a specified delay.
 *
 * Example:
 * ```tsx
 * const debouncedValue = useDebounce(searchQuery, 300);
 * ```
 */
export function useDebounce<T>(value: T, delay = 300): T {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useMousePosition                                                       */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Track mouse position relative to an element or viewport.
 * Useful for spotlight/gradient-follow-cursor effects.
 *
 * Example:
 * ```tsx
 * const [ref, pos] = useMousePosition();
 * return <div ref={ref} style={{ background: `radial-gradient(circle at ${pos.x}px ${pos.y}px, ...)` }} />;
 * ```
 */
export function useMousePosition(elementRef?: React.RefObject<HTMLElement>) {
  const [position, setPosition] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (elementRef?.current) {
        const rect = elementRef.current.getBoundingClientRect();
        setPosition({
          x: e.clientX - rect.left,
          y: e.clientY - rect.top,
        });
      } else {
        setPosition({ x: e.clientX, y: e.clientY });
      }
    };

    window.addEventListener("mousemove", handler);
    return () => window.removeEventListener("mousemove", handler);
  }, [elementRef]);

  return position;
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useScrollPosition                                                      */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Track scroll position for sticky headers, scroll-to-top buttons, etc.
 *
 * Example:
 * ```tsx
 * const scrollY = useScrollPosition();
 * const isScrolled = scrollY > 50;
 * ```
 */
export function useScrollPosition(): number {
  const [scrollY, setScrollY] = useState(0);

  useEffect(() => {
    const handler = () => setScrollY(window.scrollY);

    // Throttle with requestAnimationFrame
    let ticking = false;
    const throttledHandler = () => {
      if (!ticking) {
        requestAnimationFrame(() => {
          handler();
          ticking = false;
        });
        ticking = true;
      }
    };

    window.addEventListener("scroll", throttledHandler, { passive: true });
    return () => window.removeEventListener("scroll", throttledHandler);
  }, []);

  return scrollY;
}

/* ═══════════════════════════════════════════════════════════════════════ */
/* useResizeObserver                                                      */
/* ═══════════════════════════════════════════════════════════════════════ */
/**
 * Observe element resize events.
 *
 * Example:
 * ```tsx
 * const [ref, rect] = useResizeObserver();
 * return <div ref={ref}>Width: {rect?.width}</div>;
 * ```
 */
export function useResizeObserver<T extends HTMLElement>() {
  const [rect, setRect] = useState<DOMRectReadOnly | null>(null);
  const observerRef = useRef<ResizeObserver | null>(null);
  const elementRef = useRef<T | null>(null);

  const ref = useCallback((node: T | null) => {
    if (observerRef.current) {
      observerRef.current.disconnect();
    }

    if (!node) {
      elementRef.current = null;
      return;
    }

    elementRef.current = node;

    observerRef.current = new ResizeObserver(([entry]) => {
      setRect(entry.contentRect);
    });

    observerRef.current.observe(node);
  }, []);

  useEffect(() => {
    return () => {
      if (observerRef.current) {
        observerRef.current.disconnect();
      }
    };
  }, []);

  return [ref, rect] as const;
}
