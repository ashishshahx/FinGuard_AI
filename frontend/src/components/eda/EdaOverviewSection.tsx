"use client";

import { AlertTriangle, CheckCircle2, Info } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { KpiCard } from "@/components/shared/KpiCard";
import { formatCellValue } from "@/lib/chart-theme";
import type { EDASummaryResponse } from "@/types/api";

interface EdaOverviewSectionProps {
  summary: EDASummaryResponse;
}

export function EdaOverviewSection({ summary }: EdaOverviewSectionProps) {
  const fraud = summary.fraud_analysis;
  const previewColumns =
    summary.preview.length > 0 ? Object.keys(summary.preview[0]) : [];

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        <KpiCard
          label="Transactions Analyzed"
          value={summary.total_rows}
          subtext={`Max slice: ${summary.sample_rows.toLocaleString()}`}
          tone="sky"
        />
        <KpiCard
          label="Data Columns"
          value={summary.total_columns}
          subtext={`${summary.numeric_columns.length} numeric · ${summary.categorical_columns.length} category`}
        />
        <KpiCard
          label="Confirmed Fraud"
          value={
            fraud.available &&
            fraud.fraud_count !== null &&
            fraud.fraud_count !== undefined
              ? fraud.fraud_count
              : "N/A"
          }
          subtext={
            fraud.available &&
            fraud.fraud_percentage !== undefined &&
            fraud.fraud_percentage !== null
              ? `${fraud.fraud_percentage.toFixed(2)}% of sample`
              : "No fraud label column"
          }
          tone="fraud"
        />
        <KpiCard
          label="Safe Payments"
          value={
            fraud.available &&
            fraud.non_fraud_count !== null &&
            fraud.non_fraud_count !== undefined
              ? fraud.non_fraud_count
              : "N/A"
          }
          subtext={
            fraud.available &&
            fraud.non_fraud_percentage !== undefined &&
            fraud.non_fraud_percentage !== null
              ? `${fraud.non_fraud_percentage.toFixed(2)}% of sample`
              : "No fraud label column"
          }
          tone="mint"
        />
        <KpiCard
          label="Missing Values"
          value={summary.missing_values}
          subtext="Empty cells found"
          tone={summary.missing_values > 0 ? "warning" : "default"}
        />
        <KpiCard
          label="Duplicate Rows"
          value={summary.duplicate_rows}
          subtext="Exact repeats"
          tone={summary.duplicate_rows > 0 ? "warning" : "default"}
        />
      </div>

      <Card>
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>Dataset Summary &amp; Sample Rows</CardTitle>
              <CardDescription>
                Showing the first {summary.preview.length} rows out of{" "}
                {summary.total_rows.toLocaleString()} sampled records from{" "}
                <span className="font-mono text-foreground">{summary.dataset}</span>.
              </CardDescription>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge
                variant="outline"
                className={
                  summary.has_transaction_amt
                    ? "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]"
                    : "text-muted-foreground"
                }
              >
                {summary.has_transaction_amt ? (
                  <CheckCircle2 className="mr-1 size-3" aria-hidden="true" />
                ) : (
                  <Info className="mr-1 size-3" aria-hidden="true" />
                )}
                Amount Field
              </Badge>
              <Badge
                variant="outline"
                className={
                  summary.has_transaction_dt
                    ? "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]"
                    : "text-muted-foreground"
                }
              >
                {summary.has_transaction_dt ? (
                  <CheckCircle2 className="mr-1 size-3" aria-hidden="true" />
                ) : (
                  <Info className="mr-1 size-3" aria-hidden="true" />
                )}
                Time Field
              </Badge>
              {fraud.available && fraud.is_highly_imbalanced && (
                <Badge
                  variant="outline"
                  className="border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]"
                >
                  <AlertTriangle className="mr-1 size-3" aria-hidden="true" />
                  Low Fraud Share (&lt;20%)
                </Badge>
              )}
            </div>
          </div>
        </CardHeader>

        <CardContent>
          {summary.preview.length === 0 ? (
            <p className="py-6 text-center text-sm text-muted-foreground">
              No preview rows returned by the backend.
            </p>
          ) : (
            <div className="overflow-x-auto rounded-lg border border-border">
              <Table>
                <TableHeader>
                  <TableRow>
                    {previewColumns.map((col) => (
                      <TableHead
                        key={col}
                        className="whitespace-nowrap font-mono"
                      >
                        {col}
                      </TableHead>
                    ))}
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {summary.preview.map((row, idx) => (
                    <TableRow key={idx}>
                      {previewColumns.map((col) => (
                        <TableCell
                          key={col}
                          className="whitespace-nowrap font-mono"
                        >
                          {formatCellValue(row[col])}
                        </TableCell>
                      ))}
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
