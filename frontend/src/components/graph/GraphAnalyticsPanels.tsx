"use client";

import { useState } from "react";
import { AlertTriangle } from "lucide-react";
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
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import type { GraphNetworkResponse } from "@/types/api";

interface GraphAnalyticsPanelsProps {
  graph: GraphNetworkResponse;
  onSelectNodeId: (id: string) => void;
}

type AnalyticsTab = "rings" | "hubs" | "components";

export function GraphAnalyticsPanels({
  graph,
  onSelectNodeId,
}: GraphAnalyticsPanelsProps) {
  const [activeTab, setActiveTab] = useState<AnalyticsTab>("rings");

  return (
    <Card className="border-border/90 bg-[var(--surface)] shadow-none">
      <CardHeader className="border-b border-border/70 pb-3.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <CardTitle>Payment Groups &amp; Suspicious Activity</CardTitle>
            <CardDescription className="mt-0.5">
              Review suspicious payment groups, most-connected payments, and all
              related groups found in this dataset view.
            </CardDescription>
          </div>

          <SegmentedTabs
            items={[
              {
                id: "rings",
                label: "Suspicious Groups",
                count: graph.fraud_ring_candidates.length,
              },
              {
                id: "hubs",
                label: "Most Connected",
                count: graph.top_degree_nodes.length,
              },
              {
                id: "components",
                label: "All Groups",
                count: graph.components.length,
              },
            ]}
            value={activeTab}
            onChange={setActiveTab}
            roleMode="button"
            ariaLabel="Connection summary tables"
          />
        </div>
      </CardHeader>

      <CardContent>
        {activeTab === "rings" && (
          <>
            {graph.fraud_ring_candidates.length === 0 ? (
              <p className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-5 text-center text-sm text-muted-foreground">
                No suspicious payment groups found in the current dataset.
              </p>
            ) : (
              <div className="max-h-72 overflow-auto rounded-xl border border-border">
                <Table>
                  <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85">
                    <TableRow>
                      <TableHead>Group</TableHead>
                      <TableHead className="text-right">Payments</TableHead>
                      <TableHead className="text-right">
                        Confirmed Fraud
                      </TableHead>
                      <TableHead className="text-right">Risk Note</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {graph.fraud_ring_candidates.map((ring) => (
                      <TableRow
                        key={ring.component_id}
                        onClick={() =>
                          ring.sample_node_id &&
                          onSelectNodeId(ring.sample_node_id)
                        }
                        className={
                          ring.sample_node_id
                            ? "cursor-pointer hover:bg-[var(--accent-soft)]/35"
                            : undefined
                        }
                      >
                        <TableCell className="font-mono font-medium">
                          Group #{ring.component_id}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {ring.total_nodes}
                        </TableCell>
                        <TableCell className="text-right font-mono font-semibold text-red-600">
                          {ring.fraud_nodes}
                        </TableCell>
                        <TableCell className="text-right">
                          <Badge
                            variant="outline"
                            className="border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]"
                          >
                            <AlertTriangle
                              className="mr-1 size-3"
                              aria-hidden="true"
                            />
                            {ring.risk_indicator}
                          </Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </>
        )}

        {activeTab === "hubs" && (
          <>
            {graph.top_degree_nodes.length === 0 ? (
              <p className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-5 text-center text-sm text-muted-foreground">
                No connected payments found in the current dataset.
              </p>
            ) : (
              <div className="max-h-72 overflow-auto rounded-xl border border-border">
                <Table>
                  <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85">
                    <TableRow>
                      <TableHead>Payment ID</TableHead>
                      <TableHead className="text-right">
                        Connected Payments
                      </TableHead>
                      <TableHead className="text-right">Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {graph.top_degree_nodes.map((hub) => (
                      <TableRow
                        key={hub.transaction_id}
                        onClick={() => onSelectNodeId(hub.transaction_id)}
                        className="cursor-pointer"
                      >
                        <TableCell className="font-mono font-medium text-[var(--accent-deep)]">
                          {hub.transaction_id}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {hub.connections}
                        </TableCell>
                        <TableCell className="text-right">
                          <Badge
                            variant="outline"
                            className={
                              hub.is_fraud === 1
                                ? "border-red-200 bg-red-50 text-red-700"
                                : "border-green-200 bg-green-50 text-green-700"
                            }
                          >
                            {hub.is_fraud === 1 ? "Confirmed Fraud" : "Safe"}
                          </Badge>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </>
        )}

        {activeTab === "components" && (
          <>
            {graph.components.length === 0 ? (
              <p className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-5 text-center text-sm text-muted-foreground">
                No payment groups found in the current dataset.
              </p>
            ) : (
              <div className="max-h-72 overflow-auto rounded-xl border border-border">
                <Table>
                  <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85">
                    <TableRow>
                      <TableHead>Group</TableHead>
                      <TableHead className="text-right">Payments</TableHead>
                      <TableHead className="text-right">Connections</TableHead>
                      <TableHead className="text-right">
                        Confirmed Fraud
                      </TableHead>
                      <TableHead className="text-right">Fraud Share</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {graph.components.map((comp) => (
                      <TableRow
                        key={comp.component_id}
                        onClick={() =>
                          comp.sample_node_id &&
                          onSelectNodeId(comp.sample_node_id)
                        }
                        className={
                          comp.sample_node_id
                            ? "cursor-pointer hover:bg-[var(--accent-soft)]/35"
                            : undefined
                        }
                      >
                        <TableCell className="font-mono font-medium">
                          Group #{comp.component_id}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {comp.nodes}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {comp.edges}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {comp.fraud_nodes}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {(comp.fraud_rate * 100).toFixed(1)}%
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}
