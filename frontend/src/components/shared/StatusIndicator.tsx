import { cn } from "@/lib/utils";
import type { BackendConnectionState } from "@/hooks/useBackendStatus";

interface StatusIndicatorProps {
  state: BackendConnectionState;
  label?: string;
  className?: string;
}

const STATE_STYLES: Record<
  BackendConnectionState,
  { dot: string; wrapper: string; defaultLabel: string }
> = {
  connected: {
    dot: "bg-[var(--status-non-fraud)]",
    wrapper:
      "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]",
    defaultLabel: "Connected",
  },
  disconnected: {
    dot: "bg-[var(--status-fraud)]",
    wrapper:
      "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]",
    defaultLabel: "Disconnected",
  },
  checking: {
    dot: "bg-[var(--status-warning)] animate-pulse",
    wrapper:
      "border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]",
    defaultLabel: "Checking",
  },
};

export function StatusIndicator({
  state,
  label,
  className,
}: StatusIndicatorProps) {
  const styles = STATE_STYLES[state];
  return (
    <span
      role="status"
      aria-live="polite"
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium",
        styles.wrapper,
        className
      )}
    >
      <span className={cn("size-1.5 rounded-full", styles.dot)} aria-hidden="true" />
      <span>{label ?? styles.defaultLabel}</span>
    </span>
  );
}
