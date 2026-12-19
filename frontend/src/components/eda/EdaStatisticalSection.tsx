"use client";

import { useEffect, useMemo, useState } from "react";
import { Info, Loader2 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { ApiError, apiClient } from "@/lib/api";
import {
  CHART_COLORS,
  RECHARTS_TOOLTIP_ITEM_STYLE,
  RECHARTS_TOOLTIP_LABEL_STYLE,
  RECHARTS_TOOLTIP_STYLE,
  formatNumber,
} from "@/lib/chart-theme";
import type {
  EDACorrelationResponse,
  EDAFeatureResponse,
  EDASummaryResponse,
} from "@/types/api";
import { cn } from "@/lib/utils";

interface EdaStatisticalSectionProps {
  dataset: string;
  sampleRows: number;
  summary: EDASummaryResponse;
}

function getCorrelationCellStyle(value: number | null): {
  bg: string;
  text: string;
} {
  if (value === null || Number.isNaN(value)) {
    return { bg: "rgba(233, 230, 245, 0.75)", text: "#3C3489" };
  }
  const abs = Math.min(Math.abs(value), 1);
  if (value >= 0) {
    return {
      bg: `rgba(91, 83, 200, ${(0.1 + abs * 0.65).toFixed(2)})`,
      text: abs > 0.55 ? "#FFFFFF" : "#0F0E16",
    };
  }
  return {
    bg: `rgba(156, 54, 181, ${(0.1 + abs * 0.65).toFixed(2)})`,
    text: abs > 0.55 ? "#FFFFFF" : "#0F0E16",
  };
}

export function EdaStatisticalSection({
  dataset,
  sampleRows,
  summary,
}: EdaStatisticalSectionProps) {
  const [featureKindFilter, setFeatureKindFilter] = useState<
    "all" | "numeric" | "categorical"
  >("all");
  const filteredColumns = useMemo(() => {
    if (featureKindFilter === "numeric") return summary.numeric_columns;
    if (featureKindFilter === "categorical") return summary.categorical_columns;
    return [...summary.numeric_columns, ...summary.categorical_columns];
  }, [featureKindFilter, summary.categorical_columns, summary.numeric_columns]);

  const [selectedColumn, setSelectedColumn] = useState<string>(
    summary.numeric_columns.includes("TransactionAmt")
      ? "TransactionAmt"
      : summary.numeric_columns[0] ?? summary.categorical_columns[0] ?? ""
  );
  const [bins, setBins] = useState<number>(30);
  const [featureData, setFeatureData] = useState<EDAFeatureResponse | null>(null);
  const [featureLoading, setFeatureLoading] = useState(false);
  const [featureError, setFeatureError] = useState<string | null>(null);

  const [maxCorrCols, setMaxCorrCols] = useState<number>(15);
  const [corrData, setCorrData] = useState<EDACorrelationResponse | null>(null);
  const [corrLoading, setCorrLoading] = useState(false);
  const [corrError, setCorrError] = useState<string | null>(null);
  const [hoveredCell, setHoveredCell] = useState<{
    row: string;
    col: string;
    value: number | null;
  } | null>(null);

  useEffect(() => {
    if (filteredColumns.length > 0 && !filteredColumns.includes(selectedColumn)) {
      setSelectedColumn(filteredColumns[0]);
    }
  }, [filteredColumns, selectedColumn]);

  useEffect(() => {
    if (!selectedColumn) return;
    let active = true;
    setFeatureLoading(true);
    setFeatureError(null);

    apiClient
      .getEdaFeature({
        dataset,
        column: selectedColumn,
        sampleRows,
        bins,
      })
      .then((res) => {
        if (active) setFeatureData(res);
      })
      .catch((err: unknown) => {
        if (!active) return;
        setFeatureError(
          err instanceof ApiError
            ? err.message
            : "Failed to load feature distribution."
        );
      })
      .finally(() => {
        if (active) setFeatureLoading(false);
      });

    return () => {
      active = false;
    };
  }, [dataset, sampleRows, selectedColumn, bins]);

  useEffect(() => {
    if (summary.numeric_columns.length < 2) {
      setCorrData(null);
      setCorrError(null);
      return;
    }

    let active = true;
    setCorrLoading(true);
    setCorrError(null);

    apiClient
      .getEdaCorrelation({
        dataset,
        sampleRows,
        maxColumns: maxCorrCols,
      })
      .then((res) => {
        if (active) {
          setCorrData(res);
          setHoveredCell(null);
        }
      })
      .catch((err: unknown) => {
        if (!active) return;
        setCorrError(
          err instanceof ApiError
            ? err.message
            : "Failed to compute correlation matrix."
        );
      })
      .finally(() => {
        if (active) setCorrLoading(false);
      });

    return () => {
      active = false;
    };
  }, [dataset, sampleRows, maxCorrCols, summary.numeric_columns.length]);

  const strongestPairs = useMemo(() => {
    if (!corrData) return [];
    const pairs: { a: string; b: string; r: number }[] = [];
    for (let i = 0; i < corrData.columns.length; i++) {
      for (let j = i + 1; j < corrData.columns.length; j++) {
        const val = corrData.matrix[i]?.[j];
        if (typeof val === "number" && !Number.isNaN(val)) {
          pairs.push({
            a: corrData.columns[i],
            b: corrData.columns[j],
            r: val,
          });
        }
      }
    }
    return pairs.sort((x, y) => Math.abs(y.r) - Math.abs(x.r)).slice(0, 8);
  }, [corrData]);

  return (
    <div className="space-y-5">
      <Card>
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <CardTitle>Inspect a Single Column</CardTitle>
              <CardDescription>
                Pick any column below to see its value distribution and summary statistics.
              </CardDescription>
            </div>
            <div className="flex flex-wrap items-center gap-1.5">
              {(["all", "numeric", "categorical"] as const).map((kind) => (
                <button
                  key={kind}
                  type="button"
                  onClick={() => setFeatureKindFilter(kind)}
                  className={cn(
                    "rounded-md border px-3 py-1.5 text-[13px] font-medium capitalize transition-colors",
                    featureKindFilter === kind
                      ? "border-primary/40 bg-accent text-accent-foreground"
                      : "border-border bg-surface-subtle text-muted-foreground hover:text-foreground"
                  )}
                >
                  {kind}
                  {kind === "numeric" && ` (${summary.numeric_columns.length})`}
                  {kind === "categorical" &&
                    ` (${summary.categorical_columns.length})`}
                </button>
              ))}
            </div>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          {featureKindFilter === "categorical" &&
          summary.categorical_columns.length === 0 ? (
            <div className="flex items-start gap-2.5 rounded-lg border border-border bg-surface-subtle p-4 text-sm text-muted-foreground">
              <Info className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
              <span>
                Dataset <span className="font-mono text-foreground">{dataset}</span>{" "}
                has no text category columns (for example,{" "}
                <code className="font-mono">processed.csv</code> already stores
                categories like card types and product codes as numbers).
              </span>
            </div>
          ) : (
            <>
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                <div className="space-y-1.5">
                  <label
                    htmlFor="eda-feature-select"
                    className="block text-[13px] font-medium text-muted-foreground"
                  >
                    Select Column
                  </label>
                  <select
                    id="eda-feature-select"
                    value={selectedColumn}
                    onChange={(e) => setSelectedColumn(e.target.value)}
                    className="fg-select font-mono"
                  >
                    {filteredColumns.map((col) => (
                      <option key={col} value={col}>
                        {col}
                      </option>
                    ))}
                  </select>
                </div>

                {featureData?.feature_type !== "categorical" && (
                  <div className="space-y-1.5">
                    <label
                      htmlFor="eda-feature-bins"
                      className="block text-[13px] font-medium text-muted-foreground"
                    >
                      Chart Detail
                    </label>
                    <select
                      id="eda-feature-bins"
                      value={bins}
                      onChange={(e) => setBins(Number(e.target.value))}
                      className="fg-select"
                    >
                      {[10, 20, 30, 50, 75, 100].map((val) => (
                        <option key={val} value={val}>
                          {val} bars
                        </option>
                      ))}
                    </select>
                  </div>
                )}
              </div>

              {featureError && <ErrorBanner message={featureError} />}

              {featureLoading ? (
                <div className="flex h-60 items-center justify-center rounded-lg border border-border bg-surface-subtle text-sm text-muted-foreground">
                  <Loader2 className="mr-2 size-4 animate-spin text-primary" />
                  Loading feature distribution...
                </div>
              ) : featureData ? (
                <div className="space-y-4">
                  {featureData.stats && (
                    <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                      <KpiCard
                        label="Mean"
                        value={formatNumber(featureData.stats.mean)}
                      />
                      <KpiCard
                        label="Median"
                        value={formatNumber(featureData.stats.median)}
                        tone="mint"
                      />
                      <KpiCard
                        label="Min"
                        value={formatNumber(featureData.stats.min)}
                      />
                      <KpiCard
                        label="Max"
                        value={formatNumber(featureData.stats.max)}
                        tone="warning"
                      />
                    </div>
                  )}

                  {featureData.feature_type === "numeric" ? (
                    <div className="h-64 w-full min-w-0">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={featureData.histogram}
                          margin={{ top: 8, right: 12, left: 4, bottom: 14 }}
                        >
                          <CartesianGrid
                            strokeDasharray="3 3"
                            stroke={CHART_COLORS.grid}
                            vertical={false}
                          />
                          <XAxis
                            dataKey="label"
                            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                            interval="preserveStartEnd"
                            minTickGap={26}
                            axisLine={{ stroke: CHART_COLORS.grid }}
                            tickLine={false}
                          />
                          <YAxis
                            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                            axisLine={false}
                            tickLine={false}
                          />
                          <Tooltip
                            contentStyle={RECHARTS_TOOLTIP_STYLE}
                            itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                            labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                          />
                          <Bar
                            dataKey="count"
                            fill={CHART_COLORS.mint}
                            radius={[3, 3, 0, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="h-72 w-full min-w-0">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={featureData.top_categories}
                          layout="vertical"
                          margin={{ top: 6, right: 16, left: 24, bottom: 6 }}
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
                            dataKey="category"
                            width={110}
                            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                            axisLine={false}
                            tickLine={false}
                          />
                          <Tooltip
                            contentStyle={RECHARTS_TOOLTIP_STYLE}
                            itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                            labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                          />
                          <Bar
                            dataKey="count"
                            fill={CHART_COLORS.sky}
                            radius={[0, 4, 4, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  )}
                </div>
              ) : null}
            </>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <CardTitle>How Columns Relate to Each Other</CardTitle>
              <CardDescription>
                Correlation matrix (blue = move together, red = move oppositely). Hover any cell to inspect.
              </CardDescription>
            </div>
            <div className="flex items-center gap-2">
              <label
                htmlFor="corr-col-limit"
                className="text-[13px] font-medium text-muted-foreground"
              >
                Columns:
              </label>
              <select
                id="corr-col-limit"
                value={maxCorrCols}
                onChange={(e) => setMaxCorrCols(Number(e.target.value))}
                className="fg-select h-9 w-28"
              >
                {[10, 15, 20, 30, 50].map((num) => (
                  <option key={num} value={num}>
                    First {num}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          {summary.numeric_columns.length < 2 ? (
            <p className="text-sm text-muted-foreground">
              At least two numeric columns are required for correlation analysis.
            </p>
          ) : corrError ? (
            <ErrorBanner message={corrError} />
          ) : corrLoading || !corrData ? (
            <div className="flex h-60 items-center justify-center rounded-lg border border-border bg-surface-subtle text-sm text-muted-foreground">
              <Loader2 className="mr-2 size-4 animate-spin text-primary" />
              Calculating column relationships...
            </div>
          ) : (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border bg-surface-subtle px-3.5 py-2.5 text-sm">
                <div>
                  {hoveredCell ? (
                    <span>
                      <span className="font-mono font-semibold text-foreground">
                        {hoveredCell.row}
                      </span>{" "}
                      &times;{" "}
                      <span className="font-mono font-semibold text-foreground">
                        {hoveredCell.col}
                      </span>{" "}
                      ={" "}
                      <span className="font-mono font-semibold text-primary">
                        {hoveredCell.value !== null
                          ? hoveredCell.value.toFixed(4)
                          : "N/A"}
                      </span>
                    </span>
                  ) : (
                    <span className="text-muted-foreground">
                      Hover or focus any cell to inspect exact Pearson correlation (-1.0 to +1.0).
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-3 text-xs text-muted-foreground">
                  <span className="flex items-center gap-1">
                    <span
                      className="inline-block size-3 rounded-sm"
                      style={{ backgroundColor: "rgba(255, 59, 48, 0.58)" }}
                    />
                    -1.0
                  </span>
                  <span className="flex items-center gap-1">
                    <span
                      className="inline-block size-3 rounded-sm"
                      style={{ backgroundColor: "rgba(229, 229, 234, 0.9)" }}
                    />
                    0.0
                  </span>
                  <span className="flex items-center gap-1">
                    <span
                      className="inline-block size-3 rounded-sm"
                      style={{ backgroundColor: "rgba(0, 122, 255, 0.58)" }}
                    />
                    +1.0
                  </span>
                </div>
              </div>

              <div className="overflow-x-auto rounded-lg border border-border bg-card p-2">
                <table className="border-collapse text-xs">
                  <thead>
                    <tr>
                      <th className="sticky left-0 z-10 bg-card px-2 py-1.5 text-left font-mono text-muted-foreground">
                        Feature
                      </th>
                      {corrData.columns.map((col) => (
                        <th
                          key={col}
                          className="max-w-[82px] truncate px-1.5 py-1.5 text-center font-mono font-medium text-muted-foreground"
                          title={col}
                        >
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {corrData.columns.map((rowCol, rIdx) => (
                      <tr key={rowCol}>
                        <td
                          className="sticky left-0 z-10 max-w-[140px] truncate bg-card px-2 py-1.5 font-mono text-xs font-medium text-foreground"
                          title={rowCol}
                        >
                          {rowCol}
                        </td>
                        {corrData.columns.map((colCol, cIdx) => {
                          const val = corrData.matrix[rIdx]?.[cIdx] ?? null;
                          const style = getCorrelationCellStyle(val);
                          return (
                            <td key={colCol} className="p-0.5">
                              <button
                                type="button"
                                onMouseEnter={() =>
                                  setHoveredCell({
                                    row: rowCol,
                                    col: colCol,
                                    value: val,
                                  })
                                }
                                onFocus={() =>
                                  setHoveredCell({
                                    row: rowCol,
                                    col: colCol,
                                    value: val,
                                  })
                                }
                                className="flex h-7 w-13 items-center justify-center rounded-sm font-mono text-[11px] font-medium transition-opacity hover:opacity-90 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                                style={{
                                  backgroundColor: style.bg,
                                  color: style.text,
                                }}
                                title={`${rowCol} × ${colCol}: ${
                                  val !== null ? val.toFixed(4) : "N/A"
                                }`}
                              >
                                {val !== null ? val.toFixed(2) : "—"}
                              </button>
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {strongestPairs.length > 0 && (
                <div className="space-y-2">
                  <p className="text-[13px] font-medium text-muted-foreground">
                    Strongest Column Pairs (Top {strongestPairs.length})
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {strongestPairs.map((pair) => (
                      <Badge
                        key={`${pair.a}-${pair.b}`}
                        variant="outline"
                        className="font-mono text-xs"
                      >
                        {pair.a} &harr; {pair.b}:{" "}
                        <span
                          className={cn(
                            "ml-1 font-semibold",
                            pair.r >= 0
                              ? "text-[var(--status-non-fraud)]"
                              : "text-[var(--status-fraud)]"
                          )}
                        >
                          {pair.r >= 0 ? `+${pair.r.toFixed(3)}` : pair.r.toFixed(3)}
                        </span>
                      </Badge>
                    ))}
                  </div>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
