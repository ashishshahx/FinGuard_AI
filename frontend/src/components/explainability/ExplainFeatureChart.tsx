"use client";

import { useMemo, useState } from "react";
import { ChevronDown, ChevronUp, Info } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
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
  formatCellValue,
} from "@/lib/chart-theme";
import {
  HUMAN_FEATURE_DESCRIPTIONS,
  getHumanFeatureLabel,
} from "@/lib/feature-labels";
import type { FeatureImportanceItem } from "@/types/api";

interface ExplainFeatureChartProps {
  features: FeatureImportanceItem[];
  rawFeatures: Record<string, unknown>;
}

export function ExplainFeatureChart({
  features,
  rawFeatures,
}: ExplainFeatureChartProps) {
  const [showTechnical, setShowTechnical] = useState(false);

  const chartData = useMemo(
    () =>
      features.map((item) => ({
        ...item,
        display_label: getHumanFeatureLabel(item.feature_name),
      })),
    [features]
  );

  return (
    <Card className="border-border/90 bg-[var(--surface)] shadow-none">
      <CardHeader className="border-b border-border/70 pb-3.5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <CardTitle>What Influenced This Decision?</CardTitle>
            <CardDescription className="mt-0.5">
              Shows how strongly each payment detail contributed to the final
              result, ranked from highest to lowest.
            </CardDescription>
          </div>
          {features.length > 0 && (
            <button
              type="button"
              onClick={() => setShowTechnical((prev) => !prev)}
              aria-expanded={showTechnical}
              className="inline-flex items-center gap-1.5 rounded-full border border-border bg-[var(--surface-2)]/45 px-3.5 py-1.5 text-xs font-semibold text-foreground/80 transition-colors hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)] hover:text-[var(--accent-deep)]"
            >
              <span>View Technical Details</span>
              {showTechnical ? (
                <ChevronUp className="size-3.5" aria-hidden="true" />
              ) : (
                <ChevronDown className="size-3.5" aria-hidden="true" />
              )}
            </button>
          )}
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="flex items-start gap-2 rounded-xl border border-border bg-[var(--surface-2)]/35 px-3.5 py-2.5 text-xs text-muted-foreground">
          <Info
            className="mt-0.5 size-4 shrink-0 text-[var(--accent-strong)]"
            aria-hidden="true"
          />
          <span>
            <strong className="text-foreground">How to read these scores:</strong>{" "}
            Values range from 0 to 1 and show contribution strength (higher
            means stronger influence on the result). They do not indicate
            whether a detail increased or decreased fraud risk.
          </span>
        </div>

        {features.length === 0 ? (
          <p className="py-6 text-center text-sm text-muted-foreground">
            No influential detail scores were returned for this payment.
          </p>
        ) : (
          <div className="grid gap-5 lg:grid-cols-2">
            <div className="h-72 w-full min-w-0">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={chartData}
                  layout="vertical"
                  margin={{ top: 6, right: 18, left: 10, bottom: 6 }}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke={CHART_COLORS.grid}
                    horizontal={false}
                  />
                  <XAxis
                    type="number"
                    domain={[0, "auto"]}
                    tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    type="category"
                    dataKey="display_label"
                    width={168}
                    tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip
                    contentStyle={RECHARTS_TOOLTIP_STYLE}
                    itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                    labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                    formatter={(val) => [
                      Number(val).toFixed(4),
                      "Contribution Strength",
                    ]}
                  />
                  <Bar
                    dataKey="importance"
                    fill={CHART_COLORS.mint}
                    radius={[0, 6, 6, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="max-h-72 overflow-auto rounded-xl border border-border">
              <Table>
                <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85">
                  <TableRow>
                    <TableHead>Payment Detail</TableHead>
                    <TableHead className="text-right">Recorded Value</TableHead>
                    <TableHead className="text-right">Strength</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {features.map((item) => (
                    <TableRow key={item.feature_index}>
                      <TableCell>
                        <p className="font-medium text-foreground">
                          {getHumanFeatureLabel(item.feature_name)}
                        </p>
                        {HUMAN_FEATURE_DESCRIPTIONS[item.feature_name] && (
                          <p className="text-[11.5px] text-muted-foreground">
                            {HUMAN_FEATURE_DESCRIPTIONS[item.feature_name]}
                          </p>
                        )}
                      </TableCell>
                      <TableCell className="text-right font-mono text-muted-foreground">
                        {formatCellValue(rawFeatures[item.feature_name])}
                      </TableCell>
                      <TableCell className="text-right font-mono font-semibold text-[var(--accent-deep)]">
                        {item.importance.toFixed(4)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </div>
        )}

        {showTechnical && features.length > 0 && (
          <div className="space-y-2.5 rounded-xl border border-border bg-[var(--surface-2)]/30 p-4">
            <p className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
              Technical Feature Mapping
            </p>
            <div className="max-h-60 overflow-auto rounded-lg border border-border bg-[var(--surface)]">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Model Feature</TableHead>
                    <TableHead>Index</TableHead>
                    <TableHead className="text-right">Raw Value</TableHead>
                    <TableHead className="text-right">
                      Attribution Score
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {features.map((item) => (
                    <TableRow key={`tech-${item.feature_index}`}>
                      <TableCell className="font-mono text-xs font-semibold text-foreground">
                        {item.feature_name}
                      </TableCell>
                      <TableCell className="font-mono text-xs text-muted-foreground">
                        #{item.feature_index}
                      </TableCell>
                      <TableCell className="text-right font-mono text-xs text-muted-foreground">
                        {formatCellValue(rawFeatures[item.feature_name])}
                      </TableCell>
                      <TableCell className="text-right font-mono text-xs font-semibold text-[var(--accent-deep)]">
                        {item.importance.toFixed(4)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
