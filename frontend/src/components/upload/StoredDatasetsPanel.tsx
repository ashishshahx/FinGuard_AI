"use client";

import Link from "next/link";
import { ArrowRight, Database, RefreshCw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { cn } from "@/lib/utils";

export function StoredDatasetsPanel() {
  const { connectionState, datasets, refresh, setSelectedDataset } = useBackendStatus();

  return (
    <Card className="border-border/90 bg-[var(--surface)] shadow-none">
      <CardHeader className="flex flex-row items-start justify-between gap-3 border-b border-border/70 pb-3.5">
        <div>
          <CardTitle className="flex items-center gap-2">
            <span className="flex size-7 shrink-0 items-center justify-center rounded-lg border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
              <Database className="size-3.5" aria-hidden="true" />
            </span>
            <span>Server Datasets</span>
          </CardTitle>
          <CardDescription className="mt-1">
            Active CSV files stored on the backend for insights, scoring, network maps, and explainability.
          </CardDescription>
        </div>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => void refresh()}
          disabled={connectionState === "checking"}
          className="rounded-full px-3.5"
        >
          <RefreshCw
            className={cn(
              "size-3.5",
              connectionState === "checking" && "animate-spin"
            )}
            aria-hidden="true"
          />
          <span>Refresh</span>
        </Button>
      </CardHeader>
      <CardContent>
        {connectionState === "disconnected" ? (
          <p className="text-sm text-[var(--status-fraud)]">
            Could not check saved files because the server is offline.
          </p>
        ) : connectionState === "checking" && datasets.length === 0 ? (
          <div className="grid gap-4 sm:grid-cols-2">
            {[1, 2].map((i) => (
              <div
                key={i}
                className="h-[124px] animate-pulse rounded-xl border border-border bg-surface-subtle"
              />
            ))}
          </div>
        ) : (
          <div className="grid items-stretch gap-4 sm:grid-cols-2">
            {datasets.map((dataset) => (
              <div
                key={dataset.name}
                className={cn(
                  "flex h-full min-h-[124px] flex-col justify-between gap-3 rounded-xl border p-4 transition-colors",
                  dataset.available
                    ? "border-[var(--color-9)]/65 bg-[var(--surface)]"
                    : "border-border bg-[var(--surface-2)]/35"
                )}
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="truncate font-mono text-sm font-semibold text-foreground">
                      {dataset.name}
                    </p>
                    <p className="mt-1 text-[13px] text-muted-foreground">
                      {dataset.available
                        ? `${dataset.size_mb.toFixed(2)} MB (${dataset.size_bytes.toLocaleString()} bytes)`
                        : "Not uploaded yet"}
                    </p>
                  </div>
                  <Badge
                    variant="outline"
                    className={cn(
                      "inline-flex shrink-0 items-center gap-1.5 text-xs",
                      dataset.available
                        ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                        : "border-border bg-[var(--surface)] text-muted-foreground"
                    )}
                  >
                    <span
                      aria-hidden="true"
                      className={cn(
                        "size-1.5 rounded-full",
                        dataset.available ? "bg-emerald-500" : "bg-muted-foreground/60"
                      )}
                    />
                    {dataset.available ? "Ready" : "Not Uploaded"}
                  </Badge>
                </div>

                {dataset.available ? (
                  <div className="flex flex-wrap items-center gap-2.5 border-t border-border/70 pt-3">
                    <Link
                      href={`/eda?dataset=${encodeURIComponent(dataset.name)}`}
                      onClick={() => setSelectedDataset(dataset.name)}
                      className="inline-flex items-center gap-1.5 rounded-full border border-[var(--color-9)]/50 bg-[var(--accent-soft)]/70 px-3 py-1 text-[12.5px] font-semibold text-[var(--accent-deep)] transition-colors hover:border-[var(--accent-strong)] hover:bg-[var(--accent-soft)]"
                    >
                      <span>Data Insights</span>
                      <ArrowRight className="size-3" aria-hidden="true" />
                    </Link>
                    <Link
                      href={`/prediction?dataset=${encodeURIComponent(dataset.name)}`}
                      onClick={() => setSelectedDataset(dataset.name)}
                      className="inline-flex items-center gap-1.5 rounded-full border border-border bg-[var(--surface-2)]/45 px-3 py-1 text-[12.5px] font-semibold text-foreground/80 transition-colors hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)]/50 hover:text-[var(--accent-deep)]"
                    >
                      <span>Score Fraud</span>
                      <ArrowRight className="size-3" aria-hidden="true" />
                    </Link>
                  </div>
                ) : (
                  <div className="border-t border-border/60 pt-3">
                    <p className="text-[12px] text-muted-foreground">
                      Use the upload form below to save a file to this slot.
                    </p>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
