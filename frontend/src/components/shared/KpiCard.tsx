import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

export type KpiTone = "default" | "mint" | "fraud" | "warning" | "sky";

interface KpiCardProps {
  label: string;
  value: string | number;
  subtext?: string;
  tone?: KpiTone;
  icon?: LucideIcon;
  className?: string;
}

const TONE_STYLES: Record<
  KpiTone,
  { wrapper: string; label: string; value: string; iconBg: string }
> = {
  default: {
    wrapper: "border-border bg-card hover:border-[var(--brand-accent)]",
    label: "text-muted-foreground",
    value: "text-foreground",
    iconBg: "border-border bg-muted text-muted-foreground",
  },
  mint: {
    wrapper:
      "border-[var(--status-non-fraud-border)] bg-[linear-gradient(180deg,color-mix(in_srgb,var(--color-13)_28%,var(--surface))_0%,var(--surface)_100%)]",
    label: "text-[var(--status-non-fraud)]",
    value: "text-foreground",
    iconBg:
      "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]",
  },
  fraud: {
    wrapper:
      "border-[var(--status-fraud-border)] bg-[linear-gradient(180deg,color-mix(in_srgb,var(--color-12)_34%,var(--surface))_0%,var(--surface)_100%)]",
    label: "text-[var(--status-fraud)]",
    value: "text-foreground",
    iconBg:
      "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]",
  },
  warning: {
    wrapper:
      "border-[var(--status-warning-border)] bg-[linear-gradient(180deg,color-mix(in_srgb,var(--color-11)_24%,var(--surface))_0%,var(--surface)_100%)]",
    label: "text-[var(--status-warning)]",
    value: "text-foreground",
    iconBg:
      "border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]",
  },
  sky: {
    wrapper:
      "border-[var(--status-info-border)] bg-[linear-gradient(180deg,var(--accent-soft)_0%,var(--surface)_100%)]",
    label: "text-[var(--status-info)]",
    value: "text-foreground",
    iconBg:
      "border-[var(--status-info-border)] bg-[var(--status-info-muted)] text-[var(--status-info)]",
  },
};

export function KpiCard({
  label,
  value,
  subtext,
  tone = "default",
  icon: Icon,
  className,
}: KpiCardProps) {
  const styles = TONE_STYLES[tone];

  return (
    <div
      className={cn(
        "relative overflow-hidden rounded-xl border p-3.5 transition-colors duration-150",
        styles.wrapper,
        className
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <p className={cn("text-[13px] font-semibold tracking-wide", styles.label)}>
          {label}
        </p>
        {Icon && (
          <span
            className={cn(
              "flex size-7 shrink-0 items-center justify-center rounded-md border",
              styles.iconBg
            )}
          >
            <Icon className="size-4" aria-hidden="true" />
          </span>
        )}
      </div>
      <p
        className={cn(
          "mt-2 truncate font-sans text-2xl font-bold tracking-tight tabular-nums",
          styles.value
        )}
      >
        {typeof value === "number" ? value.toLocaleString() : value}
      </p>
      {subtext && (
        <p className="mt-1.5 truncate text-xs text-muted-foreground">
          {subtext}
        </p>
      )}
    </div>
  );
}
