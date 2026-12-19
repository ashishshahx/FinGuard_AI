"use client";

import { cn } from "@/lib/utils";

export interface SegmentedTabItem<T extends string> {
  id: T;
  label: string;
  count?: number;
}

interface SegmentedTabsProps<T extends string> {
  items: readonly SegmentedTabItem<T>[];
  value: T;
  onChange: (value: T) => void;
  ariaLabel?: string;
  roleMode?: "tab" | "button";
  className?: string;
}

export function SegmentedTabs<T extends string>({
  items,
  value,
  onChange,
  ariaLabel,
  roleMode = "tab",
  className,
}: SegmentedTabsProps<T>) {
  return (
    <div
      role={roleMode === "tab" ? "tablist" : "group"}
      aria-label={ariaLabel}
      className={cn(
        "inline-flex flex-wrap items-center gap-1 rounded-full border border-border bg-[var(--surface-2)] p-1",
        className
      )}
    >
      {items.map((item) => {
        const active = item.id === value;
        return (
          <button
            key={item.id}
            type="button"
            role={roleMode === "tab" ? "tab" : undefined}
            aria-selected={roleMode === "tab" ? active : undefined}
            aria-pressed={roleMode === "button" ? active : undefined}
            onClick={() => onChange(item.id)}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-[13px] font-semibold transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              active
                ? "bg-[var(--accent-strong)] text-[var(--surface)] shadow-xs"
                : "text-muted-foreground hover:bg-[var(--surface)] hover:text-foreground"
            )}
          >
            <span>{item.label}</span>
            {typeof item.count === "number" && (
              <span
                className={cn(
                  "rounded px-1.5 py-0.5 font-mono text-xs leading-none tabular-nums",
                  active
                    ? "bg-[var(--surface)]/20 text-[var(--surface)]"
                    : "bg-[var(--color-14)] text-[var(--accent-deep)]"
                )}
              >
                {item.count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
