import { Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

interface WorkspaceSkeletonProps {
  message?: string;
  kpiCount?: number;
  className?: string;
}

export function WorkspaceSkeleton({
  message = "Loading data, please wait...",
  kpiCount = 4,
  className,
}: WorkspaceSkeletonProps) {
  return (
    <div aria-busy="true" className={cn("space-y-4", className)}>
      <div
        className={cn(
          "grid gap-3",
          kpiCount === 6
            ? "grid-cols-2 sm:grid-cols-3 lg:grid-cols-6"
            : "grid-cols-2 lg:grid-cols-4"
        )}
      >
        {Array.from({ length: kpiCount }).map((_, idx) => (
          <div
            key={idx}
            className="h-20 animate-pulse rounded-xl border border-border bg-card p-3.5"
          >
            <div className="h-2.5 w-20 rounded bg-muted" />
            <div className="mt-3 h-5 w-24 rounded bg-muted" />
          </div>
        ))}
      </div>

      <div className="flex h-64 flex-col items-center justify-center gap-2.5 rounded-xl border border-border bg-card text-sm text-muted-foreground">
        <Loader2 className="size-5 animate-spin text-primary" aria-hidden="true" />
        <span>{message}</span>
      </div>
    </div>
  );
}
