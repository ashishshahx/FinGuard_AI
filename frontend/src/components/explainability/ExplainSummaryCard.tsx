"use client";

import { CheckCircle2, FileText, Info, ShieldAlert } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { DEFAULT_FRAUD_THRESHOLD } from "@/lib/constants";
import { formatCellValue } from "@/lib/chart-theme";
import {
  getHumanEntityLabel,
  getHumanFeatureLabel,
} from "@/lib/feature-labels";
import type { ExplainResponse, ModelMetadata } from "@/types/api";

interface ExplainSummaryCardProps {
  explain: ExplainResponse;
  modelMetadata: ModelMetadata | null;
  sampleSize?: number;
}

export function ExplainSummaryCard({
  explain,
  modelMetadata,
  sampleSize = 400,
}: ExplainSummaryCardProps) {
  const isFraud =
    explain.prediction.predicted_class === 1 ||
    explain.prediction.label === "Fraud";
  const fraudPct = (explain.prediction.fraud_probability * 100).toFixed(2);
  const nonFraudPct = (explain.prediction.non_fraud_probability * 100).toFixed(
    2
  );
  const topFeatures = explain.feature_importance.slice(0, 5);
  const topThreeFeatures = explain.feature_importance.slice(0, 3);
  const topNeighbor = explain.important_neighbors[0];
  const topEdge = explain.edge_importance[0];
  const entityLabel = getHumanEntityLabel(explain.local_graph.entity_column);

  return (
    <Card className="border-border/90 bg-[var(--surface)] shadow-none">
      <CardHeader className="border-b border-border/70 pb-3.5">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <CardTitle>
              {isFraud
                ? "Why This Payment Was Flagged"
                : "Why This Payment Was Considered Safe"}
            </CardTitle>
            <CardDescription className="mt-0.5">
              A simple summary of the fraud check result and the key payment
              details behind it.
            </CardDescription>
          </div>
          {modelMetadata && (
            <Badge variant="outline" className="text-xs">
              {modelMetadata.input_dim} payment details reviewed
            </Badge>
          )}
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="grid gap-4 lg:grid-cols-2">
          {/* A. Why This Payment Was Flagged / Considered Safe */}
          <div className="space-y-3 rounded-xl border border-border bg-[var(--surface-2)]/35 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
              {isFraud ? (
                <ShieldAlert
                  className="size-4 text-[var(--status-fraud)]"
                  aria-hidden="true"
                />
              ) : (
                <CheckCircle2
                  className="size-4 text-[var(--status-non-fraud)]"
                  aria-hidden="true"
                />
              )}
              <span>
                {isFraud
                  ? "Why This Payment Was Flagged"
                  : "Why This Payment Was Considered Safe"}
              </span>
            </div>

            <ul className="space-y-2.5 text-[13.5px] leading-relaxed text-muted-foreground">
              <li>
                &bull; This payment was marked{" "}
                <span
                  className={
                    isFraud
                      ? "font-semibold text-[var(--status-fraud)]"
                      : "font-semibold text-[var(--status-non-fraud)]"
                  }
                >
                  {isFraud ? "Suspicious (High Risk)" : "Safe (Low Risk)"}
                </span>{" "}
                with a{" "}
                <span className="font-mono font-semibold text-foreground">
                  {fraudPct}%
                </span>{" "}
                fraud risk ({nonFraudPct}% safe confidence; alert limit is{" "}
                <span className="font-mono text-foreground">
                  {(DEFAULT_FRAUD_THRESHOLD * 100).toFixed(0)}%
                </span>
                ).
              </li>

              <li>
                &bull; The most influential payment details in this review were{" "}
                {topThreeFeatures.length > 0 ? (
                  <span className="font-medium text-foreground">
                    {topThreeFeatures
                      .map((f) => getHumanFeatureLabel(f.feature_name))
                      .join(", ")}
                  </span>
                ) : (
                  "not returned."
                )}
                .
              </li>

              <li>
                &bull; Grouped with{" "}
                <span className="font-semibold text-foreground">
                  {explain.local_graph.local_nodes}
                </span>{" "}
                related payments sharing the same{" "}
                <span className="font-medium text-foreground">
                  {entityLabel}
                </span>
                {explain.local_graph.entity_value
                  ? ` (${explain.local_graph.entity_value})`
                  : ""}
                , including{" "}
                <span className="font-semibold text-foreground">
                  {explain.local_graph.local_fraud_nodes}
                </span>{" "}
                confirmed past fraud{" "}
                {explain.local_graph.local_fraud_nodes === 1 ? "case" : "cases"}.
              </li>

              {topNeighbor && (
                <li>
                  &bull; Closest related payment:{" "}
                  <span className="font-mono font-medium text-foreground">
                    Payment{" "}
                    {topNeighbor.neighbor_transaction_id ??
                      `#${topNeighbor.neighbor_node}`}
                  </span>{" "}
                  (connection strength{" "}
                  <span className="font-mono text-foreground">
                    {topNeighbor.importance.toFixed(3)}
                  </span>
                  {topEdge
                    ? `; strongest link strength ${topEdge.importance.toFixed(3)}`
                    : ""}
                  ).
                </li>
              )}
            </ul>

            <div className="flex items-start gap-1.5 pt-1 text-xs text-muted-foreground">
              <Info className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
              <span>
                Reviewed against{" "}
                <span className="font-mono text-foreground">{sampleSize}</span>{" "}
                recent payments. Select 1,200 payments above to match the Check
                Fraud page.
              </span>
            </div>
          </div>

          {/* B. Important Payment Details */}
          <div className="space-y-3 rounded-xl border border-border bg-[var(--surface-2)]/35 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
              <FileText
                className="size-4 text-[var(--accent-strong)]"
                aria-hidden="true"
              />
              <span>Important Payment Details</span>
            </div>

            {topFeatures.length === 0 ? (
              <p className="text-[13px] text-muted-foreground">
                No payment detail breakdowns were returned for this check.
              </p>
            ) : (
              <div className="divide-y divide-border/70 rounded-xl border border-border bg-[var(--surface)]">
                {topFeatures.map((item) => {
                  const humanLabel = getHumanFeatureLabel(item.feature_name);
                  const rawVal = formatCellValue(
                    explain.transaction_features[item.feature_name]
                  );
                  return (
                    <div
                      key={item.feature_index}
                      className="flex items-center justify-between gap-3 px-3.5 py-2.5 text-[13px]"
                    >
                      <div className="min-w-0">
                        <p className="truncate font-semibold text-foreground">
                          {humanLabel}
                        </p>
                        <p className="text-[11.5px] text-muted-foreground">
                          Contribution strength:{" "}
                          <span className="font-mono">
                            {item.importance.toFixed(3)}
                          </span>
                        </p>
                      </div>
                      <span className="shrink-0 rounded-md bg-[var(--surface-2)]/70 px-2.5 py-1 font-mono text-[13px] font-semibold text-foreground">
                        {rawVal}
                      </span>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
