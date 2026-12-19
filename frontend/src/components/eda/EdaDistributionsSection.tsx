"use client";

import { AlertTriangle, Info } from "lucide-react";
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
import { KpiCard } from "@/components/shared/KpiCard";
import {
  CHART_COLORS,
  RECHARTS_TOOLTIP_ITEM_STYLE,
  RECHARTS_TOOLTIP_LABEL_STYLE,
  RECHARTS_TOOLTIP_STYLE,
  formatNumber,
} from "@/lib/chart-theme";
import type {
  EDADistributionsResponse,
  EDASummaryResponse,
} from "@/types/api";

interface EdaDistributionsSectionProps {
  summary: EDASummaryResponse;
  distributions: EDADistributionsResponse;
}

export function EdaDistributionsSection({
  summary,
  distributions,
}: EdaDistributionsSectionProps) {
  const fraud = summary.fraud_analysis;
  const classChartData = fraud.available
    ? [
        {
          name: "Non-Fraud",
          count: fraud.non_fraud_count ?? 0,
          percentage: fraud.non_fraud_percentage ?? 0,
          color: CHART_COLORS.mint,
        },
        {
          name: "Fraud",
          count: fraud.fraud_count ?? 0,
          percentage: fraud.fraud_percentage ?? 0,
          color: CHART_COLORS.fraud,
        },
      ]
    : [];

  return (
    <div className="space-y-5">
      <Card>
        <CardHeader className="pb-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>Fraud vs. Safe Transactions</CardTitle>
              <CardDescription>
                Breakdown of safe and fraudulent payments found in the selected data sample.
              </CardDescription>
            </div>
            {fraud.available && fraud.is_highly_imbalanced && (
              <Badge
                variant="outline"
                className="border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]"
              >
                <AlertTriangle className="mr-1 size-3" aria-hidden="true" />
                Mostly Safe ({fraud.fraud_percentage?.toFixed(2)}% Fraud)
              </Badge>
            )}
          </div>
        </CardHeader>
        <CardContent>
          {!fraud.available ? (
            <div className="flex items-center gap-2 rounded-lg border border-border bg-surface-subtle p-4 text-sm text-muted-foreground">
              <Info className="size-4 shrink-0" aria-hidden="true" />
              <span>
                Column <code className="font-mono">isFraud</code> is not present in{" "}
                <span className="font-mono">{summary.dataset}</span>.
              </span>
            </div>
          ) : (
            <div className="grid gap-6 lg:grid-cols-2">
              <div className="min-w-0">
                <p className="mb-2 text-[13px] font-medium text-muted-foreground">
                  Transaction Counts
                </p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={classChartData}
                      margin={{ top: 10, right: 16, left: 4, bottom: 4 }}
                    >
                      <CartesianGrid
                        strokeDasharray="3 3"
                        stroke={CHART_COLORS.grid}
                        vertical={false}
                      />
                      <XAxis
                        dataKey="name"
                        tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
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
                        formatter={(value, _name, item) => [
                          `${Number(value).toLocaleString()} (${(
                            item?.payload?.percentage ?? 0
                          ).toFixed(2)}%)`,
                          "Transactions",
                        ]}
                      />
                      <Bar dataKey="count" radius={[6, 6, 0, 0]} maxBarSize={72}>
                        {classChartData.map((entry) => (
                          <Cell key={entry.name} fill={entry.color} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="min-w-0">
                <p className="mb-2 text-[13px] font-medium text-muted-foreground">
                  Percentage Share
                </p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={classChartData}
                        dataKey="count"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        innerRadius={56}
                        outerRadius={88}
                        paddingAngle={3}
                        stroke="none"
                        isAnimationActive={false}
                      >
                        {classChartData.map((entry) => (
                          <Cell key={entry.name} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={RECHARTS_TOOLTIP_STYLE}
                        itemStyle={RECHARTS_TOOLTIP_ITEM_STYLE}
                        labelStyle={RECHARTS_TOOLTIP_LABEL_STYLE}
                        formatter={(value, name, item) => [
                          `${Number(value).toLocaleString()} (${(
                            item?.payload?.percentage ?? 0
                          ).toFixed(2)}%)`,
                          String(name),
                        ]}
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
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle>Payment Amount Breakdown</CardTitle>
          <CardDescription>
            How payment amounts are spread out, comparing safe and fraudulent transactions.
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-5">
          {!distributions.has_transaction_amt ? (
            <div className="flex items-center gap-2 rounded-lg border border-border bg-surface-subtle p-4 text-sm text-muted-foreground">
              <Info className="size-4 shrink-0" aria-hidden="true" />
              <span>
                Column <code className="font-mono">TransactionAmt</code> is not
                present in <span className="font-mono">{summary.dataset}</span>.
              </span>
            </div>
          ) : (
            <>
              {distributions.amount_stats && (
                <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <KpiCard
                    label="Average Amount"
                    value={formatNumber(distributions.amount_stats.mean)}
                  />
                  <KpiCard
                    label="Typical (Median)"
                    value={formatNumber(distributions.amount_stats.median)}
                    tone="mint"
                  />
                  <KpiCard
                    label="Smallest Amount"
                    value={formatNumber(distributions.amount_stats.min)}
                  />
                  <KpiCard
                    label="Largest Amount"
                    value={formatNumber(distributions.amount_stats.max)}
                    tone="warning"
                  />
                </div>
              )}

              <div className="min-w-0">
                <p className="mb-2 text-[13px] font-medium text-muted-foreground">
                  Payment Amount Distribution ({distributions.amount_histogram.length} bins)
                </p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={distributions.amount_histogram}
                      margin={{ top: 8, right: 12, left: 4, bottom: 16 }}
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
                        minTickGap={28}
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
                        formatter={(value) => [
                          Number(value).toLocaleString(),
                          "Transactions",
                        ]}
                      />
                      <Bar
                        dataKey="count"
                        fill={CHART_COLORS.sky}
                        radius={[3, 3, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {distributions.amount_by_fraud_boxplot.length > 0 && (
                <div className="grid gap-5 lg:grid-cols-2">
                  <div className="min-w-0">
                    <p className="mb-2 text-[13px] font-medium text-muted-foreground">
                      Typical &amp; Average Amounts (Safe vs. Fraud)
                    </p>
                    <div className="h-56 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={distributions.amount_by_fraud_boxplot}
                          margin={{ top: 8, right: 12, left: 4, bottom: 4 }}
                        >
                          <CartesianGrid
                            strokeDasharray="3 3"
                            stroke={CHART_COLORS.grid}
                            vertical={false}
                          />
                          <XAxis
                            dataKey="status"
                            tick={{ fill: CHART_COLORS.axis, fontSize: 12 }}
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
                            formatter={(value) => formatNumber(Number(value))}
                          />
                          <Legend
                            wrapperStyle={{
                              fontSize: "13px",
                              color: CHART_COLORS.legend,
                            }}
                          />
                          <Bar
                            dataKey="median"
                            name="Median"
                            fill={CHART_COLORS.mint}
                            radius={[4, 4, 0, 0]}
                          />
                          <Bar
                            dataKey="mean"
                            name="Mean"
                            fill={CHART_COLORS.warning}
                            radius={[4, 4, 0, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div className="min-w-0">
                    <p className="mb-2 text-[13px] font-medium text-muted-foreground">
                      Amount Percentile Summary
                    </p>
                    <div className="overflow-x-auto rounded-lg border border-border">
                      <Table>
                        <TableHeader>
                          <TableRow>
                            <TableHead>Group</TableHead>
                            <TableHead className="text-right">Count</TableHead>
                            <TableHead className="text-right">25th %</TableHead>
                            <TableHead className="text-right">Typical</TableHead>
                            <TableHead className="text-right">75th %</TableHead>
                            <TableHead className="text-right">Max</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {distributions.amount_by_fraud_boxplot.map((item) => (
                            <TableRow key={item.status}>
                              <TableCell className="font-medium">
                                <span
                                  className={
                                    item.status === "Fraud"
                                      ? "text-[var(--status-fraud)]"
                                      : "text-[var(--status-non-fraud)]"
                                  }
                                >
                                  {item.status}
                                </span>
                              </TableCell>
                              <TableCell className="text-right font-mono">
                                {item.count.toLocaleString()}
                              </TableCell>
                              <TableCell className="text-right font-mono">
                                {formatNumber(item.q1)}
                              </TableCell>
                              <TableCell className="text-right font-mono">
                                {formatNumber(item.median)}
                              </TableCell>
                              <TableCell className="text-right font-mono">
                                {formatNumber(item.q3)}
                              </TableCell>
                              <TableCell className="text-right font-mono">
                                {formatNumber(item.max)}
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle>Activity Over Time</CardTitle>
          <CardDescription>
            Transaction volume across time windows (<code className="font-mono">TransactionDT</code>).
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!distributions.has_transaction_dt ? (
            <div className="flex items-center gap-2 rounded-lg border border-border bg-surface-subtle p-4 text-sm text-muted-foreground">
              <Info className="size-4 shrink-0" aria-hidden="true" />
              <span>
                Column <code className="font-mono">TransactionDT</code> is not
                present in <span className="font-mono">{summary.dataset}</span>.
              </span>
            </div>
          ) : (
            <div className="h-64 w-full min-w-0">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={distributions.time_histogram}
                  margin={{ top: 8, right: 12, left: 4, bottom: 16 }}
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
                    minTickGap={30}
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
                    formatter={(value) => [
                      Number(value).toLocaleString(),
                      "Transactions",
                    ]}
                  />
                  <Bar
                    dataKey="count"
                    fill={CHART_COLORS.mint}
                    radius={[3, 3, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
