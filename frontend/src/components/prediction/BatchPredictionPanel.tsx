"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Download, Loader2, Play, Search, Upload } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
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
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { UploadDropzone } from "@/components/upload/UploadDropzone";
import { ApiError, apiClient } from "@/lib/api";
import {
  CHART_COLORS,
  RECHARTS_TOOLTIP_ITEM_STYLE,
  RECHARTS_TOOLTIP_LABEL_STYLE,
  RECHARTS_TOOLTIP_STYLE,
} from "@/lib/chart-theme";
import { triggerFileDownload } from "@/lib/csv-export";
import { validateCsvFile } from "@/lib/upload-validation";
import type { BatchPredictResponse } from "@/types/api";

interface BatchPredictionPanelProps {
  dataset: string;
  modelReady: boolean;
  initialSourceMode?: BatchSourceMode;
}

type BatchSourceMode = "dataset" | "upload";

export function BatchPredictionPanel({
  dataset,
  modelReady,
  initialSourceMode = "dataset",
}: BatchPredictionPanelProps) {
  const [sourceMode, setSourceMode] = useState<BatchSourceMode>(initialSourceMode);

  useEffect(() => {
    setSourceMode(initialSourceMode);
  }, [initialSourceMode]);

  useEffect(() => {
    setResult(null);
    setErrorMessage(null);
  }, [dataset, sourceMode]);
  const [count, setCount] = useState<number>(100);
  const [batchFile, setBatchFile] = useState<File | null>(null);
  const [fileError, setFileError] = useState<string | null>(null);

  const [isRunning, setIsRunning] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [result, setResult] = useState<BatchPredictResponse | null>(null);
  const [labelFilter, setLabelFilter] = useState<"all" | "Fraud" | "Non-Fraud">(
    "all"
  );
  const [txSearch, setTxSearch] = useState("");

  const handleFileSelect = (file: File | null) => {
    setBatchFile(file);
    setErrorMessage(null);
    if (!file) {
      setFileError(null);
      return;
    }
    const check = validateCsvFile(file);
    setFileError(check.valid ? null : (check.error ?? "Invalid CSV file."));
  };

  const handleRunBatch = async () => {
    if (!modelReady || isRunning) return;
    setErrorMessage(null);

    if (sourceMode === "upload") {
      const check = validateCsvFile(batchFile);
      if (!check.valid || !batchFile) {
        setFileError(check.error ?? "Please select a valid CSV file.");
        return;
      }
    }

    setIsRunning(true);
    try {
      const res =
        sourceMode === "dataset"
          ? await apiClient.predictBatch({ dataset, count })
          : await apiClient.predictBatchUpload(batchFile as File, count);
      setResult(res);
    } catch (err: unknown) {
      setErrorMessage(
        err instanceof ApiError ? err.message : "Batch prediction failed."
      );
    } finally {
      setIsRunning(false);
    }
  };

  const handleDownloadCsv = async () => {
    if (!result) return;
    setIsExporting(true);
    try {
      if (sourceMode === "dataset") {
        const csvText = await apiClient.exportBatchCsv({ dataset, count });
        triggerFileDownload(csvText, "gnn_fraud_predictions.csv");
      } else if (batchFile) {
        const csvText = await apiClient.exportBatchUploadCsv(batchFile, count);
        triggerFileDownload(csvText, "gnn_batch_upload_predictions.csv");
      }
    } catch (err: unknown) {
      setErrorMessage(
        err instanceof ApiError ? err.message : "CSV export failed."
      );
    } finally {
      setIsExporting(false);
    }
  };

  const filteredPredictions = useMemo(() => {
    if (!result) return [];
    const q = txSearch.trim().toLowerCase();
    return result.predictions.filter((item) => {
      if (labelFilter !== "all" && item.prediction_label !== labelFilter) {
        return false;
      }
      if (q && !String(item.transaction_id).toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });
  }, [result, labelFilter, txSearch]);

  const summaryChartData = useMemo(() => {
    if (!result) return [];
    return [
      {
        name: "Non-Fraud",
        count: result.summary["Non-Fraud"] ?? 0,
        color: CHART_COLORS.mint,
      },
      {
        name: "Fraud",
        count: result.summary.Fraud ?? 0,
        color: CHART_COLORS.fraud,
      },
    ];
  }, [result]);

  return (
    <div className="space-y-5">
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-3.5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <CardTitle>Batch Payment Check</CardTitle>
              <CardDescription>
                Score up to 1,500 transactions at once and download the complete
                results as a CSV file.
              </CardDescription>
            </div>

            <SegmentedTabs
              items={[
                { id: "dataset", label: "Use Saved Dataset" },
                { id: "upload", label: "Upload CSV File" },
              ]}
              value={sourceMode}
              onChange={setSourceMode}
              roleMode="button"
              ariaLabel="Batch source"
            />
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          {sourceMode === "upload" && (
            <UploadDropzone
              selectedFile={batchFile}
              onFileSelect={handleFileSelect}
              disabled={isRunning}
              validationError={fileError}
            />
          )}

          <div className="grid gap-4 sm:grid-cols-2 sm:items-end">
            <div className="space-y-1.5">
              <label
                htmlFor="batch-row-count"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Payments to Check (up to 1,500 at once)
              </label>
              <select
                id="batch-row-count"
                value={count}
                onChange={(e) => setCount(Number(e.target.value))}
                disabled={isRunning}
                className="fg-select"
              >
                {[25, 50, 100, 250, 500, 1000, 1500].map((val) => (
                  <option key={val} value={val}>
                    {val.toLocaleString()} transactions
                  </option>
                ))}
              </select>
            </div>

            <div className="flex flex-wrap gap-2">
              <Button
                type="button"
                onClick={() => void handleRunBatch()}
                disabled={!modelReady || isRunning}
                className="h-10 rounded-full px-5"
              >
                {isRunning ? (
                  <Loader2 className="size-4 animate-spin" aria-hidden="true" />
                ) : sourceMode === "upload" ? (
                  <Upload className="size-4" aria-hidden="true" />
                ) : (
                  <Play className="size-4" aria-hidden="true" />
                )}
                <span>
                  {isRunning ? "Checking Payments..." : "Check Batch Risk"}
                </span>
              </Button>

              {result && (
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => void handleDownloadCsv()}
                  disabled={isExporting}
                  className="h-10 rounded-full px-4"
                >
                  {isExporting ? (
                    <Loader2 className="size-3.5 animate-spin" />
                  ) : (
                    <Download className="size-3.5" aria-hidden="true" />
                  )}
                  <span>Download Results CSV</span>
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {errorMessage && (
        <ErrorBanner title="Batch Check Failed" message={errorMessage} />
      )}

      {result && (
        <Card className="border-border/90 bg-[var(--surface)] shadow-none">
          <CardHeader className="pb-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <CardTitle>Batch Check Summary</CardTitle>
                <CardDescription>
                  Checked {result.scored_count.toLocaleString()} payments from{" "}
                  <span className="font-mono text-foreground">
                    {result.dataset}
                  </span>
                  {result.total_rows_in_file
                    ? ` (${result.total_rows_in_file.toLocaleString()} total rows in file)`
                    : ""}
                  .
                </CardDescription>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <div className="relative w-44">
                  <Search
                    className="pointer-events-none absolute top-3 left-3 size-4 text-muted-foreground"
                    aria-hidden="true"
                  />
                  <input
                    type="text"
                    value={txSearch}
                    onChange={(e) => setTxSearch(e.target.value)}
                    placeholder="Filter ID..."
                    aria-label="Filter batch predictions by Transaction ID"
                    className="fg-input pr-2.5 pl-9 font-mono"
                  />
                </div>
                <SegmentedTabs
                  items={[
                    { id: "all", label: "All" },
                    { id: "Fraud", label: "Fraud", count: result.summary.Fraud ?? 0 },
                    {
                      id: "Non-Fraud",
                      label: "Safe",
                      count: result.summary["Non-Fraud"] ?? 0,
                    },
                  ]}
                  value={labelFilter}
                  onChange={setLabelFilter}
                  roleMode="button"
                  ariaLabel="Filter check results"
                />
              </div>
            </div>
          </CardHeader>

          <CardContent className="space-y-5">
            <div className="grid gap-4 lg:grid-cols-3">
              <div className="grid grid-cols-2 gap-3 lg:col-span-1 lg:grid-cols-1">
                <KpiCard
                  label="Flagged as Fraud"
                  value={result.summary.Fraud ?? 0}
                  tone="fraud"
                />
                <KpiCard
                  label="Marked Safe"
                  value={result.summary["Non-Fraud"] ?? 0}
                  tone="mint"
                />
              </div>

              <div className="h-44 min-w-0 lg:col-span-2">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={summaryChartData}
                    layout="vertical"
                    margin={{ top: 8, right: 20, left: 20, bottom: 8 }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke={CHART_COLORS.grid}
                      horizontal={false}
                    />
                    <XAxis
                      type="number"
                      tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <YAxis
                      type="category"
                      dataKey="name"
                      width={90}
                      tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip
                      contentStyle={RECHARTS_TOOLTIP_STYLE}
                      itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                      labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                    />
                    <Bar dataKey="count" radius={[0, 5, 5, 0]} maxBarSize={36}>
                      {summaryChartData.map((entry) => (
                        <Cell key={entry.name} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="max-h-96 overflow-auto rounded-lg border border-border">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Transaction ID</TableHead>
                    <TableHead>Result</TableHead>
                    <TableHead className="text-right">Fraud Risk</TableHead>
                    <TableHead className="text-right">Risk Level</TableHead>
                    <TableHead className="text-right">Actual Record</TableHead>
                    {sourceMode === "dataset" && (
                      <TableHead className="text-right">Details</TableHead>
                    )}
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredPredictions.length === 0 ? (
                    <TableRow>
                      <TableCell
                        colSpan={sourceMode === "dataset" ? 6 : 5}
                        className="py-8 text-center text-sm text-muted-foreground"
                      >
                        No predictions match your current search or filter.
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredPredictions.slice(0, 150).map((item) => {
                    const isFraud = item.prediction_label === "Fraud";
                    const pct = item.fraud_probability * 100;
                    return (
                      <TableRow key={`${item.graph_node_index}-${item.transaction_id}`}>
                        <TableCell className="font-mono font-semibold text-foreground">
                          {String(item.transaction_id)}
                        </TableCell>
                        <TableCell>
                          <Badge
                            variant="outline"
                            className={
                              isFraud
                                ? "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]"
                                : "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]"
                            }
                          >
                            {isFraud ? "Fraud" : "Safe"}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-right">
                          <div className="inline-flex items-center gap-2">
                            <div className="h-1.5 w-14 overflow-hidden rounded-full bg-muted">
                              <div
                                className={
                                  isFraud
                                    ? "h-full bg-[var(--status-fraud)]"
                                    : "h-full bg-[var(--status-non-fraud)]"
                                }
                                style={{ width: `${Math.min(100, pct)}%` }}
                              />
                            </div>
                            <span className="w-14 text-right font-mono">
                              {pct.toFixed(2)}%
                            </span>
                          </div>
                        </TableCell>
                        <TableCell className="text-right text-muted-foreground">
                          {isFraud ? "High Risk" : "Low Risk"}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {item.actual_label === null ||
                          item.actual_label === undefined
                            ? "N/A"
                            : item.actual_label === 1
                            ? "Fraud"
                            : "Safe"}
                        </TableCell>
                        {sourceMode === "dataset" && (
                          <TableCell className="text-right">
                            <Link
                              href={`/explainability?dataset=${encodeURIComponent(
                                dataset
                              )}&tx=${encodeURIComponent(
                                String(item.transaction_id)
                              )}`}
                              className="font-medium text-primary hover:underline"
                            >
                              See Why
                            </Link>
                          </TableCell>
                        )}
                      </TableRow>
                    );
                  })
                  )}
                </TableBody>
              </Table>
            </div>
            {filteredPredictions.length > 150 && (
              <p className="text-xs text-muted-foreground">
                Showing first 150 matching rows in table preview. Use Download
                CSV to export all {result.scored_count.toLocaleString()} scored
                records.
              </p>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
