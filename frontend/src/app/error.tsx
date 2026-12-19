"use client";

import { useEffect } from "react";
import { AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("FinGuard AI route error:", error);
  }, [error]);

  return (
    <div className="flex min-h-[50vh] flex-col items-center justify-center rounded-xl border border-border bg-card p-8 text-center">
      <div className="mb-4 flex size-11 items-center justify-center rounded-full border border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]">
        <AlertTriangle className="size-5" aria-hidden="true" />
      </div>
      <h2 className="text-lg font-semibold text-foreground">
        Something went wrong
      </h2>
      <p className="mt-1.5 max-w-md text-sm text-muted-foreground">
        {error.message || "An unexpected error occurred while rendering this view."}
      </p>
      <Button type="button" onClick={reset} className="mt-5">
        Try again
      </Button>
    </div>
  );
}
