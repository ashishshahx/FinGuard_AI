"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  Search,
  ShieldAlert,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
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
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { formatCellValue } from "@/lib/chart-theme";
import type { DatasetUploadResponse } from "@/types/api";
import { cn } from "@/lib/utils";

type ResultTab = "preview" | "schema" | "missing" | "numeric";

interface UploadResultPanelProps {
  result: DatasetUploadResponse;
}

export function UploadResultPanel({ result }: UploadResultPanelProps) {
  const [activeTab, setActiveTab] = useState<ResultTab>("preview");
  const [columnFilter, setColumnFilter] = useState("");
  const previewColumns =
    result.preview.length > 0 ? Object.keys(result.preview[0]) : [];

  const filteredSchema = useMemo(() => {
    const q = columnFilter.trim().toLowerCase();
    if (!q) return result.schema_info;
    return result.schema_info.filter((c) =>
      c.column.toLowerCase().includes(q)
    );
  }, [result.schema_info, columnFilter]);

  const tabs: { id: ResultTab; label: string; count?: number }[] = [
    { id: "preview", label: "Data Preview", count: result.preview.length },
    { id: "schema", label: "Columns & Types", count: result.schema_info.length },
    {
      id: "missing",
      label: "Missing Data",
      count: result.missing_analysis_top30.length,
    },
    {
      id: "numeric",
      label: "Number Summary",
      count: result.numeric_summary.length,
    },
  ];

  const isFullyValid =
    result.validation.has_required_columns &&
    result.validation.has_gat_features &&
    result.validation.warnings.length === 0;

  return (
    <div className="space-y-5">
      {/* Status & Dataset Summary */}
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-3.5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <CardTitle className="flex items-center gap-2">
                <CheckCircle2
                  className="size-4 text-[var(--status-non-fraud)]"
                  aria-hidden="true"
                />
                <span className="truncate font-mono">{result.file_name}</span>
              </CardTitle>
              <CardDescription className="mt-1">
                {result.file_size_mb.toFixed(2)} MB &middot;{" "}
                {result.saved
                  ? `Saved as ${result.saved_as}${
                      result.backup_path
                        ? ` (previous version backed up at ${result.backup_path})`
                        : ""
                    }`
                  : "Previewed only (server datasets unchanged)"}
              </CardDescription>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge
                variant="outline"
                className={cn(
                  "text-xs",
                  result.saved
                    ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                    : "border-border bg-[var(--surface-2)]/50 text-muted-foreground"
                )}
              >
                {result.saved ? `Saved: ${result.saved_as}` : "Preview Only"}
              </Badge>
              {result.saved && result.saved_as && (
                <>
                  <Link
                    href={`/eda?dataset=${encodeURIComponent(result.saved_as)}`}
                    className={cn(
                      buttonVariants({ variant: "outline", size: "sm" }),
                      "rounded-full"
                    )}
                  >
                    <span>View Insights</span>
                    <ArrowRight className="size-3.5" aria-hidden="true" />
                  </Link>
                  <Link
                    href={`/prediction?dataset=${encodeURIComponent(result.saved_as)}`}
                    className={cn(
                      buttonVariants({ variant: "outline", size: "sm" }),
                      "rounded-full"
                    )}
                  >
                    <span>Run Fraud Check</span>
                    <ArrowRight className="size-3.5" aria-hidden="true" />
                  </Link>
                </>
              )}
            </div>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
            <KpiCard
              label="Total Rows"
              value={result.rows}
              tone="sky"
              className="shadow-none"
            />
            <KpiCard
              label="Total Columns"
              value={result.columns}
              className="shadow-none"
            />
            <KpiCard
              label="Missing Values"
              value={result.missing_values}
              tone={result.missing_values > 0 ? "warning" : "mint"}
              className="shadow-none"
            />
            <KpiCard
              label="Duplicate Rows"
              value={result.duplicate_rows}
              tone={result.duplicate_rows > 0 ? "warning" : "default"}
              className="shadow-none"
            />
            <KpiCard
              label="Number Columns"
              value={result.numeric_columns_count}
              className="shadow-none"
            />
            <KpiCard
              label="Category Columns"
              value={result.categorical_columns_count}
              className="shadow-none"
            />
          </div>

          {/* Clear Validation Summary */}
          <div
            role="status"
            className={cn(
              "flex flex-wrap items-center justify-between gap-3 rounded-xl border px-4 py-3 text-[13px]",
              isFullyValid
                ? "border-emerald-200 bg-emerald-50/70 text-emerald-800"
                : "border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]"
            )}
          >
            <div className="flex items-center gap-2 font-medium">
              {isFullyValid ? (
                <CheckCircle2 className="size-4 shrink-0 text-emerald-600" aria-hidden="true" />
              ) : (
                <AlertTriangle className="size-4 shrink-0" aria-hidden="true" />
              )}
              <span>
                {isFullyValid
                  ? "Validation Summary: All required columns and fraud-check fields are present."
                  : "Validation Summary: Review the missing fields or notices below before saving for fraud checks."}
              </span>
            </div>
            <span className="font-mono text-xs">
              {result.rows.toLocaleString()} rows &middot;{" "}
              {result.columns.toLocaleString()} columns
            </span>
          </div>

          {/* Column & Compatibility Check */}
          <div className="grid gap-3 md:grid-cols-2">
            <div
              className={cn(
                "rounded-xl border p-4",
                result.validation.has_required_columns
                  ? "border-border bg-[var(--surface-2)]/35"
                  : "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)]/35"
              )}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[13px] font-semibold text-foreground">
                  Basic Columns Check
                </span>
                <Badge
                  variant="outline"
                  className={cn(
                    "text-xs",
                    result.validation.has_required_columns
                      ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                      : "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]"
                  )}
                >
                  {result.validation.has_required_columns ? "Passed" : "Incomplete"}
                </Badge>
              </div>
              <p className="mt-1.5 text-[13px] text-muted-foreground">
                Required:{" "}
                <span className="font-mono text-foreground">
                  {result.validation.required_columns.join(", ")}
                </span>
              </p>
              {!result.validation.has_required_columns && (
                <div className="mt-2 flex flex-wrap items-center gap-1.5">
                  <span className="text-[12px] font-semibold text-[var(--status-fraud)]">
                    Missing:
                  </span>
                  {result.validation.missing_required_columns.map((col) => (
                    <span
                      key={col}
                      className="rounded-md border border-[var(--status-fraud-border)] bg-[var(--surface)] px-2 py-0.5 font-mono text-[11.5px] text-[var(--status-fraud)]"
                    >
                      {col}
                    </span>
                  ))}
                </div>
              )}
            </div>

            <div
              className={cn(
                "rounded-xl border p-4",
                result.validation.has_gat_features
                  ? "border-border bg-[var(--surface-2)]/35"
                  : "border-[var(--status-warning-border)] bg-[var(--status-warning-muted)]/35"
              )}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-[13px] font-semibold text-foreground">
                  Fraud Check Compatibility
                </span>
                <Badge
                  variant="outline"
                  className={cn(
                    "text-xs",
                    result.validation.has_gat_features
                      ? "border-emerald-200 bg-emerald-50 text-emerald-700"
                      : "border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]"
                  )}
                >
                  {result.validation.has_gat_features
                    ? `Ready (${result.validation.gat_required_features.length} fields)`
                    : `${result.validation.missing_gat_features.length} Missing`}
                </Badge>
              </div>
              {result.validation.has_gat_features ? (
                <p className="mt-1.5 text-[13px] text-muted-foreground">
                  Includes all {result.validation.gat_required_features.length} payment
                  fields needed for automated fraud checks.
                </p>
              ) : (
                <div className="mt-2 flex flex-wrap items-center gap-1.5">
                  <span className="text-[12px] font-semibold text-[var(--status-warning)]">
                    Missing fields:
                  </span>
                  {result.validation.missing_gat_features
                    .slice(0, 6)
                    .map((col) => (
                      <span
                        key={col}
                        className="rounded-md border border-[var(--status-warning-border)] bg-[var(--surface)] px-2 py-0.5 font-mono text-[11.5px] text-[var(--status-warning)]"
                      >
                        {col}
                      </span>
                    ))}
                  {result.validation.missing_gat_features.length > 6 && (
                    <span className="text-[12px] text-[var(--status-warning)]">
                      +{result.validation.missing_gat_features.length - 6} more
                    </span>
                  )}
                </div>
              )}
            </div>
          </div>

          {result.validation.warnings.length > 0 && (
            <div
              role="status"
              className="flex items-start gap-2.5 rounded-xl border border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] p-3.5 text-[13px] text-[var(--status-warning)]"
            >
              <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
              <ul className="space-y-0.5">
                {result.validation.warnings.map((warning) => (
                  <li key={warning}>{warning}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Fraud Class Breakdown */}
          {result.fraud_distribution.available && (
            <div className="rounded-xl border border-border bg-surface-subtle p-4">
              <div className="flex flex-wrap items-center justify-between gap-2 text-[13px]">
                <span className="flex items-center gap-1.5 font-medium text-foreground">
                  <ShieldAlert className="size-4 text-primary" aria-hidden="true" />
                  Recorded Labels (<code className="font-mono">isFraud</code>)
                </span>
                <div className="flex items-center gap-4 font-mono text-xs">
                  <span className="text-[var(--status-non-fraud)]">
                    Safe:{" "}
                    {(result.fraud_distribution.non_fraud_count ?? 0).toLocaleString()}{" "}
                    ({(result.fraud_distribution.non_fraud_percentage ?? 0).toFixed(2)}%)
                  </span>
                  <span className="text-[var(--status-fraud)]">
                    Fraud:{" "}
                    {(result.fraud_distribution.fraud_count ?? 0).toLocaleString()}{" "}
                    ({(result.fraud_distribution.fraud_percentage ?? 0).toFixed(2)}%)
                  </span>
                </div>
              </div>
              <div
                className="mt-2.5 flex h-1.5 w-full overflow-hidden rounded-full bg-muted"
                aria-hidden="true"
              >
                <div
                  className="bg-[var(--status-non-fraud)]"
                  style={{
                    width: `${result.fraud_distribution.non_fraud_percentage ?? 0}%`,
                  }}
                />
                <div
                  className="bg-[var(--status-fraud)]"
                  style={{
                    width: `${result.fraud_distribution.fraud_percentage ?? 0}%`,
                  }}
                />
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Detailed Inspection Tables */}
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-3.5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <CardTitle>File Inspection Workbench</CardTitle>
              <CardDescription className="mt-0.5">
                Showing {result.preview.length} of{" "}
                {result.rows.toLocaleString()} total rows from{" "}
                <span className="font-mono text-foreground">
                  {result.file_name}
                </span>
              </CardDescription>
            </div>
            <SegmentedTabs
              items={tabs}
              value={activeTab}
              onChange={setActiveTab}
              ariaLabel="Dataset inspection views"
            />
          </div>
        </CardHeader>

        <CardContent className="space-y-3">
          {activeTab === "schema" && (
            <div className="relative max-w-xs">
              <Search
                className="pointer-events-none absolute top-3 left-3 size-4 text-muted-foreground"
                aria-hidden="true"
              />
              <input
                type="text"
                value={columnFilter}
                onChange={(e) => setColumnFilter(e.target.value)}
                placeholder="Filter column name..."
                aria-label="Filter schema columns"
                className="fg-input pr-3 pl-9 font-mono"
              />
            </div>
          )}

          {activeTab === "preview" && (
            <div className="max-h-[380px] overflow-auto rounded-xl border border-border">
              <Table>
                <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85 backdrop-blur-xs">
                  <TableRow>
                    {previewColumns.map((col) => (
                      <TableHead key={col} className="font-mono whitespace-nowrap">
                        {col}
                      </TableHead>
                    ))}
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {result.preview.map((row, idx) => (
                    <TableRow
                      key={idx}
                      className="even:bg-[var(--surface-2)]/25"
                    >
                      {previewColumns.map((col) => (
                        <TableCell
                          key={col}
                          className="font-mono whitespace-nowrap"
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

          {activeTab === "schema" && (
            <div className="max-h-96 overflow-auto rounded-lg border border-border">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Column</TableHead>
                    <TableHead>Data Type</TableHead>
                    <TableHead className="text-right">Missing Values</TableHead>
                    <TableHead className="text-right">Unique Values</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredSchema.map((col) => (
                    <TableRow key={col.column}>
                      <TableCell className="font-mono font-medium text-foreground">
                        {col.column}
                      </TableCell>
                      <TableCell className="font-mono text-muted-foreground">
                        {col.dtype}
                      </TableCell>
                      <TableCell className="text-right font-mono">
                        {col.missing_values.toLocaleString()}
                      </TableCell>
                      <TableCell className="text-right font-mono">
                        {col.unique_values.toLocaleString()}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}

          {activeTab === "missing" && (
            <div className="max-h-96 overflow-auto rounded-lg border border-border">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Column</TableHead>
                    <TableHead className="text-right">Missing Count</TableHead>
                    <TableHead className="text-right">Missing Share</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {result.missing_analysis_top30.map((item) => (
                    <TableRow key={item.column}>
                      <TableCell className="font-mono font-medium">
                        {item.column}
                      </TableCell>
                      <TableCell className="text-right font-mono">
                        {item.missing_values.toLocaleString()}
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="inline-flex items-center gap-2.5">
                          <div className="h-1.5 w-20 overflow-hidden rounded-full bg-muted">
                            <div
                              className="h-full bg-[var(--status-warning)]"
                              style={{
                                width: `${Math.min(100, item.missing_percentage)}%`,
                              }}
                            />
                          </div>
                          <span className="w-14 text-right font-mono">
                            {item.missing_percentage.toFixed(2)}%
                          </span>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}

          {activeTab === "numeric" && (
            <div className="max-h-96 overflow-auto rounded-lg border border-border">
              {result.numeric_summary.length === 0 ? (
                <p className="p-4 text-sm text-muted-foreground">
                  No number columns found in this file.
                </p>
              ) : (
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Column</TableHead>
                      <TableHead className="text-right">Count</TableHead>
                      <TableHead className="text-right">Mean</TableHead>
                      <TableHead className="text-right">Std</TableHead>
                      <TableHead className="text-right">Min</TableHead>
                      <TableHead className="text-right">Median</TableHead>
                      <TableHead className="text-right">Max</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {result.numeric_summary.map((item) => (
                      <TableRow key={item.column}>
                        <TableCell className="font-mono font-medium">
                          {item.column}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {item.count.toLocaleString()}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {formatCellValue(item.mean)}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {formatCellValue(item.std)}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {formatCellValue(item.min)}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {formatCellValue(item.p50)}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {formatCellValue(item.max)}
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
