"use client";

import Link from "next/link";
import { ArrowRight, CheckCircle2, FileJson, Info, ShieldAlert } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { DEFAULT_FRAUD_THRESHOLD } from "@/lib/constants";
import { triggerFileDownload } from "@/lib/csv-export";
import { cn } from "@/lib/utils";
import type { SinglePredictResponse } from "@/types/api";

interface PredictionResultCardProps {
  result: SinglePredictResponse;
  canExplain?: boolean;
}

export function PredictionResultCard({
  result,
  canExplain = false,
}: PredictionResultCardProps) {
  const threshold = result.classification_threshold ?? DEFAULT_FRAUD_THRESHOLD;
  const isFraud =
    result.predicted_class === 1 || result.prediction_label === "Fraud";
  const fraudPct = Math.max(0, Math.min(100, result.fraud_probability * 100));
  const nonFraudPct = Math.max(
    0,
    Math.min(100, result.non_fraud_probability * 100)
  );
  const riskLabel = isFraud ? "High Risk" : "Low Risk";

  const handleDownloadJson = () => {
    const safeId = String(result.transaction_id)
      .toLowerCase()
      .replace(/[^a-z0-9_-]+/g, "_");
    triggerFileDownload(
      JSON.stringify(result, null, 2),
      `fraud_prediction_${safeId}.json`,
      "application/json;charset=utf-8;"
    );
  };

  return (
    <Card
      className={cn(
        "border bg-[var(--surface)] shadow-none",
        isFraud
          ? "border-[var(--status-fraud-border)]"
          : "border-[var(--status-non-fraud-border)]"
      )}
    >
      <CardHeader className="border-b border-border/70 pb-3.5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <CardTitle className="flex items-center gap-2">
              {isFraud ? (
                <ShieldAlert
                  className="size-5 text-[var(--status-fraud)]"
                  aria-hidden="true"
                />
              ) : (
                <CheckCircle2
                  className="size-5 text-[var(--status-non-fraud)]"
                  aria-hidden="true"
                />
              )}
              <span>
                Result:{" "}
                <span
                  className={
                    isFraud
                      ? "text-[var(--status-fraud)]"
                      : "text-[var(--status-non-fraud)]"
                  }
                >
                  {isFraud ? "Suspicious (Fraud)" : "Safe (Non-Fraud)"}
                </span>
              </span>
            </CardTitle>
            <CardDescription className="mt-1">
              Payment{" "}
              <span className="font-mono text-foreground">
                {String(result.transaction_id)}
              </span>{" "}
              &middot; Compared against {result.sample_graph_size.toLocaleString()}{" "}
              payments
            </CardDescription>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Badge
              variant="outline"
              className={
                isFraud
                  ? "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]"
                  : "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]"
              }
            >
              {riskLabel}
            </Badge>
            {result.actual_label !== null && result.actual_label !== undefined && (
              <Badge variant="secondary" className="font-mono text-xs">
                Actual Record: {result.actual_label === 1 ? "Fraud" : "Safe"}
              </Badge>
            )}
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="space-y-1.5 rounded-xl border border-border bg-[var(--surface-2)]/40 px-4 py-3">
          <p className="text-[11px] font-semibold tracking-wider text-muted-foreground uppercase">
            Risk Summary
          </p>
          <p className="text-sm leading-relaxed text-muted-foreground">
            {isFraud ? (
              <>
                <strong className="text-[var(--status-fraud)]">
                  Warning — Likely Fraud:
                </strong>{" "}
                This payment scored{" "}
                <strong className="font-mono text-foreground">
                  {fraudPct.toFixed(2)}%
                </strong>{" "}
                fraud risk, which meets or exceeds the{" "}
                <strong className="font-mono text-foreground">
                  {(threshold * 100).toFixed(0)}%
                </strong>{" "}
                alert limit.
              </>
            ) : (
              <>
                <strong className="text-[var(--status-non-fraud)]">
                  Looks Safe:
                </strong>{" "}
                This payment scored{" "}
                <strong className="font-mono text-foreground">
                  {fraudPct.toFixed(2)}%
                </strong>{" "}
                fraud risk ({nonFraudPct.toFixed(2)}% safe confidence), safely
                below the{" "}
                <strong className="font-mono text-foreground">
                  {(threshold * 100).toFixed(0)}%
                </strong>{" "}
                alert limit.
              </>
            )}
          </p>
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          <div className="rounded-xl border border-border bg-surface-subtle p-3.5">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Fraud Risk Score</span>
              <span className="font-mono font-semibold tabular-nums text-[var(--status-fraud)]">
                {fraudPct.toFixed(2)}%
              </span>
            </div>
            <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[var(--color-14)]">
              <div
                className="h-full rounded-full bg-[var(--status-fraud)] transition-all duration-300"
                style={{ width: `${fraudPct}%` }}
              />
            </div>
          </div>

          <div className="rounded-xl border border-border bg-surface-subtle p-3.5">
            <div className="flex items-center justify-between text-sm">
              <span className="text-muted-foreground">Safe Confidence</span>
              <span className="font-mono font-semibold tabular-nums text-[var(--status-non-fraud)]">
                {nonFraudPct.toFixed(2)}%
              </span>
            </div>
            <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-[var(--color-14)]">
              <div
                className="h-full rounded-full bg-[var(--status-non-fraud)] transition-all duration-300"
                style={{ width: `${nonFraudPct}%` }}
              />
            </div>
          </div>
        </div>

        {/* Risk Meter */}
        <div className="rounded-xl border border-border bg-surface-subtle p-3.5">
          <div className="mb-2 flex items-center justify-between text-xs text-muted-foreground">
            <span>Safe (0%)</span>
            <span className="font-mono font-medium text-foreground">
              Alert Limit {(threshold * 100).toFixed(0)}%
            </span>
            <span>High Risk (100%)</span>
          </div>
          <div className="relative h-2.5 w-full rounded-full bg-gradient-to-r from-[var(--color-13)] via-[var(--color-11)] to-[var(--color-5)]">
            <div
              aria-hidden="true"
              className="absolute top-1/2 h-4 w-0.5 -translate-y-1/2 bg-[var(--color-1)]"
              style={{ left: `${threshold * 100}%` }}
            />
            <div
              aria-hidden="true"
              className={cn(
                "absolute top-1/2 size-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-[var(--surface)] shadow-md transition-all duration-300",
                isFraud
                  ? "bg-[var(--status-fraud)]"
                  : "bg-[var(--status-non-fraud)]"
              )}
              style={{ left: `${fraudPct}%` }}
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-[var(--surface-2)]/35 px-3.5 py-2.5 text-[13px]">
          <div className="flex items-center gap-2 text-muted-foreground">
            <Info className="size-4 shrink-0" aria-hidden="true" />
            <span>
              Payments scoring{" "}
              <span className="font-mono text-foreground">
                {threshold.toFixed(2)}
              </span>{" "}
              ({(threshold * 100).toFixed(0)}%) or higher are flagged as High Risk.
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleDownloadJson}
              className="rounded-full"
            >
              <FileJson className="size-3.5" aria-hidden="true" />
              <span>Download JSON</span>
            </Button>
            {canExplain && (
              <Link
                href={`/explainability?dataset=${encodeURIComponent(
                  result.dataset
                )}&tx=${encodeURIComponent(
                  String(result.transaction_id)
                )}&sample_size=${encodeURIComponent(
                  String(Math.min(1500, Math.max(20, result.sample_graph_size)))
                )}`}
                className={cn(
                  buttonVariants({ variant: "outline", size: "sm" }),
                  "rounded-full"
                )}
              >
                <span>See Why It Was Flagged</span>
                <ArrowRight className="size-3.5" aria-hidden="true" />
              </Link>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
