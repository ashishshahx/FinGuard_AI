"use client";

import { useMemo, useState } from "react";
import { CheckCircle2, Search } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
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
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  CHART_COLORS,
  RECHARTS_TOOLTIP_ITEM_STYLE,
  RECHARTS_TOOLTIP_LABEL_STYLE,
  RECHARTS_TOOLTIP_STYLE,
} from "@/lib/chart-theme";
import type { EDASummaryResponse } from "@/types/api";

interface EdaQualitySectionProps {
  summary: EDASummaryResponse;
}

const DTYPE_PALETTE = [
  CHART_COLORS.mint,
  CHART_COLORS.sky,
  CHART_COLORS.indigo,
  CHART_COLORS.warning,
  CHART_COLORS.fraud,
];

export function EdaQualitySection({ summary }: EdaQualitySectionProps) {
  const [columnSearch, setColumnSearch] = useState("");
  const nonZeroMissing = summary.missing_top30.filter(
    (item) => item.missing_values > 0
  );

  const filteredCardinality = useMemo(() => {
    const q = columnSearch.trim().toLowerCase();
    if (!q) return summary.high_cardinality_top30;
    return summary.high_cardinality_top30.filter((item) =>
      item.column.toLowerCase().includes(q)
    );
  }, [summary.high_cardinality_top30, columnSearch]);

  return (
    <div className="space-y-5">
      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle>Column Formats</CardTitle>
            <CardDescription>
              Data types detected across {summary.total_columns} columns in the file.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="h-56 w-full min-w-0">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={summary.dtype_distribution}
                    dataKey="count"
                    nameKey="dtype"
                    cx="50%"
                    cy="50%"
                    innerRadius={48}
                    outerRadius={80}
                    paddingAngle={3}
                    stroke="none"
                    isAnimationActive={false}
                  >
                    {summary.dtype_distribution.map((item, idx) => (
                      <Cell
                        key={item.dtype}
                        fill={DTYPE_PALETTE[idx % DTYPE_PALETTE.length]}
                      />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={RECHARTS_TOOLTIP_STYLE}
                    itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                    labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                  />
                  <Legend
                    wrapperStyle={{
                      fontSize: "13px",
                      color: CHART_COLORS.legend,
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="flex flex-wrap gap-2">
              {summary.dtype_distribution.map((item) => (
                <Badge key={item.dtype} variant="secondary" className="font-mono text-xs">
                  {item.dtype}: {item.count}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle>Missing Values Breakdown (Top 30)</CardTitle>
            <CardDescription>
              Total empty cells in sample: {summary.missing_values.toLocaleString()}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {nonZeroMissing.length === 0 ? (
              <div className="flex items-center gap-2.5 rounded-lg border border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] p-4 text-sm text-[var(--status-non-fraud)]">
                <CheckCircle2 className="size-4 shrink-0" aria-hidden="true" />
                <span>
                  Zero missing values detected across all {summary.total_columns}{" "}
                  columns in this sample.
                </span>
              </div>
            ) : (
              <div className="h-64 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={nonZeroMissing.slice(0, 12)}
                    layout="vertical"
                    margin={{ top: 4, right: 16, left: 20, bottom: 4 }}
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
                      dataKey="column"
                      width={110}
                      tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip
                      contentStyle={RECHARTS_TOOLTIP_STYLE}
                      itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                      labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                      formatter={(val, _name, item) => [
                        `${Number(val).toLocaleString()} (${
                          item?.payload?.missing_percentage ?? 0
                        }%)`,
                        "Missing",
                      ]}
                    />
                    <Bar
                      dataKey="missing_values"
                      fill={CHART_COLORS.warning}
                      radius={[0, 4, 4, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <CardTitle>
                Distinct Values per Column (Top {summary.high_cardinality_top30.length})
              </CardTitle>
              <CardDescription>
                Unique values and missingness share across columns in this sample.
              </CardDescription>
            </div>
            <div className="relative w-full sm:w-64">
              <Search
                className="pointer-events-none absolute top-3 left-3 size-4 text-muted-foreground"
                aria-hidden="true"
              />
              <input
                type="text"
                value={columnSearch}
                onChange={(e) => setColumnSearch(e.target.value)}
                placeholder="Filter column name..."
                aria-label="Filter distinct values columns"
                className="fg-input pr-3 pl-9 font-mono"
              />
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="max-h-80 overflow-auto rounded-lg border border-border">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Column</TableHead>
                  <TableHead className="text-right">Unique Values</TableHead>
                  <TableHead className="text-right">Missing Count</TableHead>
                  <TableHead className="text-right">Missing %</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredCardinality.map((item) => {
                  const miss = summary.missing_top30.find(
                    (m) => m.column === item.column
                  );
                  return (
                    <TableRow key={item.column}>
                      <TableCell className="font-mono font-medium">
                        {item.column}
                      </TableCell>
                      <TableCell className="text-right font-mono">
                        {item.unique_values.toLocaleString()}
                      </TableCell>
                      <TableCell className="text-right font-mono">
                        {miss ? miss.missing_values.toLocaleString() : "0"}
                      </TableCell>
                      <TableCell className="text-right font-mono">
                        {miss ? `${miss.missing_percentage.toFixed(2)}%` : "0.00%"}
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
