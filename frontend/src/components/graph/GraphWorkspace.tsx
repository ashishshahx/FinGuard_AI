"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  ArrowRight,
  ChevronDown,
  ChevronUp,
  Download,
  Loader2,
  Network,
  RefreshCw,
  Search,
  SlidersHorizontal,
} from "lucide-react";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button, buttonVariants } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  DatasetSelect,
  NoDatasetEmptyState,
} from "@/components/shared/DatasetSelectBar";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { WorkspaceSkeleton } from "@/components/shared/WorkspaceSkeleton";
import { ForceGraphCanvas } from "@/components/graph/ForceGraphCanvas";
import { GraphAnalyticsPanels } from "@/components/graph/GraphAnalyticsPanels";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { ApiError, apiClient } from "@/lib/api";
import { formatCellValue } from "@/lib/chart-theme";
import { triggerFileDownload } from "@/lib/csv-export";
import { getHumanEntityLabel } from "@/lib/feature-labels";
import { cn } from "@/lib/utils";
import type {
  GraphLayoutType,
  GraphNetworkResponse,
  GraphNodeItem,
  TransactionDetailResponse,
} from "@/types/api";

export function GraphWorkspace() {
  const searchParams = useSearchParams();
  const initialDataset = searchParams.get("dataset") ?? "";
  const { connectionState, datasets, selectedDataset, setSelectedDataset } =
    useBackendStatus();
  const availableDatasets = datasets.filter((d) => d.available);

  const [entityColumn, setEntityColumn] = useState<string>("");
  const [limit, setLimit] = useState<number>(100);
  const [layout, setLayout] = useState<GraphLayoutType>("spring");

  const [graph, setGraph] = useState<GraphNetworkResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedTxDetail, setSelectedTxDetail] =
    useState<TransactionDetailResponse | null>(null);
  const [txDetailLoading, setTxDetailLoading] = useState(false);
  const [nodeSearch, setNodeSearch] = useState<string>("");
  const [suspiciousOnly, setSuspiciousOnly] = useState<boolean>(false);
  const [showLabels, setShowLabels] = useState<boolean>(false);
  const [highlightSuspiciousEdges, setHighlightSuspiciousEdges] =
    useState<boolean>(true);
  const [showAdvancedSettings, setShowAdvancedSettings] = useState<boolean>(false);
  const [showAdvancedStats, setShowAdvancedStats] = useState<boolean>(false);

  useEffect(() => {
    if (
      initialDataset &&
      availableDatasets.some((d) => d.name === initialDataset) &&
      selectedDataset !== initialDataset
    ) {
      setSelectedDataset(initialDataset);
    }
  }, [initialDataset, availableDatasets, selectedDataset, setSelectedDataset]);

  const loadGraph = useCallback(async () => {
    if (!selectedDataset) return;
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const res = await apiClient.getGraphNetwork({
        dataset: selectedDataset,
        entityColumn: entityColumn || undefined,
        limit,
        layout,
      });
      setGraph(res);
      if (res.entity_column && res.entity_column !== entityColumn) {
        setEntityColumn(res.entity_column);
      }
      setSelectedNodeId((prev) =>
        prev && res.nodes.some((n) => n.id === prev) ? prev : null
      );
    } catch (err: unknown) {
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : "Unable to build transaction relationship graph."
      );
    } finally {
      setIsLoading(false);
    }
  }, [selectedDataset, entityColumn, limit, layout]);

  useEffect(() => {
    if (selectedDataset) {
      void loadGraph();
    }
  }, [selectedDataset, loadGraph]);

  const handleExportEdges = async () => {
    if (!selectedDataset || isExporting) return;
    setIsExporting(true);
    try {
      const csvText = await apiClient.exportGraphCsv({
        dataset: selectedDataset,
        entityColumn: entityColumn || undefined,
        limit,
      });
      triggerFileDownload(csvText, "fraud_graph_edges.csv");
    } catch (err: unknown) {
      setErrorMessage(
        err instanceof ApiError ? err.message : "Failed to export graph CSV."
      );
    } finally {
      setIsExporting(false);
    }
  };

  const visibleGraph = useMemo(() => {
    if (!graph) return { nodes: [], links: [] };
    if (!suspiciousOnly) {
      return { nodes: graph.nodes, links: graph.links };
    }
    const fraudIds = new Set(
      graph.nodes.filter((n) => n.is_fraud === 1).map((n) => n.id)
    );
    const keepIds = new Set(fraudIds);
    const filteredLinks = graph.links.filter((l) => {
      if (fraudIds.has(l.source) || fraudIds.has(l.target)) {
        keepIds.add(l.source);
        keepIds.add(l.target);
        return true;
      }
      return false;
    });
    const filteredNodes = graph.nodes.filter((n) => keepIds.has(n.id));
    return { nodes: filteredNodes, links: filteredLinks };
  }, [graph, suspiciousOnly]);

  const searchMatches = useMemo(() => {
    const q = nodeSearch.trim().toLowerCase();
    if (!q) return new Set<string>();
    return new Set(
      visibleGraph.nodes
        .filter(
          (n) =>
            n.id.toLowerCase().includes(q) ||
            (n.entity_value && n.entity_value.toLowerCase().includes(q))
        )
        .map((n) => n.id)
    );
  }, [visibleGraph.nodes, nodeSearch]);

  const handleSelectFirstSearchMatch = () => {
    const first = Array.from(searchMatches)[0];
    if (first) {
      setSelectedNodeId(first);
    }
  };

  const selectedNode: GraphNodeItem | null = useMemo(() => {
    if (!graph || !selectedNodeId) return null;
    return graph.nodes.find((n) => n.id === selectedNodeId) ?? null;
  }, [graph, selectedNodeId]);

  useEffect(() => {
    if (!graph?.dataset || !selectedNodeId) {
      setSelectedTxDetail(null);
      setTxDetailLoading(false);
      return;
    }
    let active = true;
    setTxDetailLoading(true);
    apiClient
      .getTransactionDetail(selectedNodeId, graph.dataset)
      .then((res) => {
        if (active) setSelectedTxDetail(res);
      })
      .catch(() => {
        if (active) setSelectedTxDetail(null);
      })
      .finally(() => {
        if (active) setTxDetailLoading(false);
      });
    return () => {
      active = false;
    };
  }, [graph?.dataset, selectedNodeId]);

  const connectedNeighbors = useMemo(() => {
    if (!graph || !selectedNodeId) return [];
    const nodeMap = new Map(graph.nodes.map((n) => [n.id, n]));
    const items: { nodeId: string; isFraud: number; shared: string[] }[] = [];
    for (const link of graph.links) {
      if (link.source === selectedNodeId) {
        const target = nodeMap.get(link.target);
        items.push({
          nodeId: link.target,
          isFraud: target?.is_fraud ?? 0,
          shared: link.shared_entities,
        });
      } else if (link.target === selectedNodeId) {
        const src = nodeMap.get(link.source);
        items.push({
          nodeId: link.source,
          isFraud: src?.is_fraud ?? 0,
          shared: link.shared_entities,
        });
      }
    }
    return items;
  }, [graph, selectedNodeId]);

  if (connectionState === "checking" && datasets.length === 0) {
    return (
      <WorkspaceSkeleton
        message="Checking available data..."
        kpiCount={6}
      />
    );
  }

  if (connectionState === "disconnected" && datasets.length === 0) {
    return (
      <ErrorBanner
        title="Server is Offline"
        message="Please start the FinGuard AI server to explore payment links."
      />
    );
  }

  if (availableDatasets.length === 0) {
    return <NoDatasetEmptyState />;
  }

  return (
    <div className="space-y-5">
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-3.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <CardTitle>Network Map Settings</CardTitle>
              <CardDescription className="mt-0.5">
                Payments sharing the same card or billing details are grouped
                together to help spot suspicious clusters.
              </CardDescription>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => void loadGraph()}
                disabled={isLoading || !selectedDataset}
                className="rounded-full px-3.5"
              >
                <RefreshCw
                  className={cn("size-3.5", isLoading && "animate-spin")}
                  aria-hidden="true"
                />
                <span>Refresh Map</span>
              </Button>
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => void handleExportEdges()}
                disabled={isLoading || isExporting || !graph}
                className="rounded-full px-3.5"
              >
                {isExporting ? (
                  <Loader2 className="size-3.5 animate-spin" />
                ) : (
                  <Download className="size-3.5" aria-hidden="true" />
                )}
                <span>Download Links CSV</span>
              </Button>
            </div>
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-3">
            <DatasetSelect
              datasets={datasets}
              value={selectedDataset}
              onChange={(ds) => {
                setSelectedDataset(ds);
                setEntityColumn("");
                setSelectedNodeId(null);
                setSelectedTxDetail(null);
              }}
              disabled={isLoading}
            />

            <div className="space-y-1.5">
              <label
                htmlFor="graph-entity-col"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Find Connections Using
              </label>
              <select
                id="graph-entity-col"
                value={entityColumn}
                onChange={(e) => setEntityColumn(e.target.value)}
                disabled={isLoading || !graph}
                className="fg-select"
              >
                {(graph?.available_entity_columns ?? ["card1"]).map((col) => (
                  <option key={col} value={col}>
                    {getHumanEntityLabel(col)}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="graph-node-limit"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Payments to Display
              </label>
              <select
                id="graph-node-limit"
                value={limit}
                onChange={(e) => setLimit(Number(e.target.value))}
                disabled={isLoading}
                className="fg-select"
              >
                {[25, 50, 100, 150, 250, 400, 500].map((val) => (
                  <option key={val} value={val}>
                    {val} payments
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-3">
            <div className="flex flex-1 items-center gap-2 sm:max-w-sm">
              <div className="relative flex-1">
                <Search
                  className="pointer-events-none absolute top-2.5 left-3 size-4 text-muted-foreground"
                  aria-hidden="true"
                />
                <input
                  type="text"
                  value={nodeSearch}
                  onChange={(e) => setNodeSearch(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      handleSelectFirstSearchMatch();
                    }
                  }}
                  placeholder="Search Payment ID or shared value..."
                  aria-label="Search payment ID or shared value"
                  className="fg-input h-9 pr-3 pl-9 font-mono"
                />
              </div>
              {nodeSearch.trim() && (
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={handleSelectFirstSearchMatch}
                  disabled={searchMatches.size === 0}
                  className="rounded-full"
                >
                  Zoom to Match ({searchMatches.size})
                </Button>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-4 text-[13px] text-muted-foreground">
              <label className="flex cursor-pointer items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={suspiciousOnly}
                  onChange={(e) => setSuspiciousOnly(e.target.checked)}
                  className="rounded border-input accent-primary"
                />
                <span>Fraud-linked only</span>
              </label>

              <button
                type="button"
                onClick={() => setShowAdvancedSettings((prev) => !prev)}
                aria-expanded={showAdvancedSettings}
                className="inline-flex items-center gap-1.5 rounded-full border border-border bg-[var(--surface-2)]/45 px-3 py-1.5 text-xs font-semibold text-foreground/80 transition-colors hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)] hover:text-[var(--accent-deep)]"
              >
                <SlidersHorizontal className="size-3.5" aria-hidden="true" />
                <span>Advanced Settings</span>
                {showAdvancedSettings ? (
                  <ChevronUp className="size-3.5" aria-hidden="true" />
                ) : (
                  <ChevronDown className="size-3.5" aria-hidden="true" />
                )}
              </button>
            </div>
          </div>

          {showAdvancedSettings && (
            <div className="grid gap-4 rounded-xl border border-border bg-[var(--surface-2)]/30 p-4 sm:grid-cols-2 sm:items-end">
              <div className="space-y-1.5">
                <label
                  htmlFor="graph-layout"
                  className="block text-[13px] font-medium text-muted-foreground"
                >
                  Map Layout
                </label>
                <select
                  id="graph-layout"
                  value={layout}
                  onChange={(e) => setLayout(e.target.value as GraphLayoutType)}
                  disabled={isLoading}
                  className="fg-select"
                >
                  <option value="spring">Smart Clusters (Default)</option>
                  <option value="circular">Circle View</option>
                  <option value="kamada_kawai">Balanced Distance</option>
                  <option value="shell">Ring View</option>
                </select>
              </div>

              <div className="flex flex-wrap items-center gap-5 pb-2 text-[13px] text-muted-foreground">
                <label className="flex cursor-pointer items-center gap-1.5">
                  <input
                    type="checkbox"
                    checked={highlightSuspiciousEdges}
                    onChange={(e) =>
                      setHighlightSuspiciousEdges(e.target.checked)
                    }
                    className="rounded border-input accent-primary"
                  />
                  <span>Highlight risky links</span>
                </label>
                <label className="flex cursor-pointer items-center gap-1.5">
                  <input
                    type="checkbox"
                    checked={showLabels}
                    onChange={(e) => setShowLabels(e.target.checked)}
                    className="rounded border-input accent-primary"
                  />
                  <span>Show ID labels</span>
                </label>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {errorMessage && (
        <ErrorBanner message={errorMessage} onRetry={() => void loadGraph()} />
      )}

      {isLoading && !graph ? (
        <WorkspaceSkeleton
          message="Building connection map..."
          kpiCount={6}
        />
      ) : graph ? (
        <>
          <div className="space-y-3">
            <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
              <KpiCard
                label="Payments Analyzed"
                value={graph.statistics.nodes}
                tone="sky"
                className="shadow-none"
              />
              <KpiCard
                label="Payment Connections"
                value={graph.statistics.edges}
                className="shadow-none"
              />
              <KpiCard
                label="Related Groups"
                value={graph.statistics.connected_components}
                className="shadow-none"
              />
              <KpiCard
                label="Confirmed Fraud Cases"
                value={graph.statistics.fraud_nodes}
                tone="fraud"
                className="shadow-none"
              />
            </div>

            <div className="flex flex-col gap-2.5">
              <div className="flex justify-end">
                <button
                  type="button"
                  onClick={() => setShowAdvancedStats((prev) => !prev)}
                  aria-expanded={showAdvancedStats}
                  className="inline-flex items-center gap-1.5 rounded-full border border-border bg-[var(--surface)] px-3.5 py-1.5 text-xs font-semibold text-foreground/80 transition-colors hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)] hover:text-[var(--accent-deep)]"
                >
                  <span>Advanced Statistics</span>
                  {showAdvancedStats ? (
                    <ChevronUp className="size-3.5" aria-hidden="true" />
                  ) : (
                    <ChevronDown className="size-3.5" aria-hidden="true" />
                  )}
                </button>
              </div>

              {showAdvancedStats && (
                <div className="grid grid-cols-1 gap-3.5 sm:grid-cols-3">
                  <KpiCard
                    label="Avg Links Each"
                    value={graph.statistics.average_degree.toFixed(2)}
                    tone="mint"
                    className="shadow-none"
                  />
                  <KpiCard
                    label="Link Density"
                    value={graph.statistics.density.toFixed(4)}
                    className="shadow-none"
                  />
                  <KpiCard
                    label="Confirmed Fraud Share"
                    value={`${graph.statistics.fraud_rate_percentage.toFixed(2)}%`}
                    tone="fraud"
                    className="shadow-none"
                  />
                </div>
              )}
            </div>
          </div>

          {/* Side-by-Side Graph Canvas & Live Node Inspector */}
          <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_360px] xl:items-start">
            <div className="min-w-0">
              {visibleGraph.nodes.length === 0 ? (
                <div className="rounded-xl border border-dashed border-border bg-card p-10 text-center text-sm text-muted-foreground">
                  No payments match &quot;Fraud-linked only&quot; in this slice.
                  Uncheck the box or increase Payments to Display.
                </div>
              ) : (
                <ForceGraphCanvas
                  nodes={visibleGraph.nodes}
                  links={visibleGraph.links}
                  layout={layout}
                  colorScheme="semantic"
                  selectedNodeId={selectedNodeId}
                  highlightedNodeIds={searchMatches}
                  showLabels={showLabels}
                  highlightSuspiciousEdges={highlightSuspiciousEdges}
                  onSelectNode={setSelectedNodeId}
                />
              )}
            </div>

            {/* Contextual Selected Payment Panel */}
            <Card className="border-border/90 bg-[var(--surface)] shadow-none xl:flex xl:h-[520px] xl:flex-col">
              <CardHeader className="border-b border-border/70 pb-3.5">
                <div className="flex items-center justify-between gap-2">
                  <CardTitle className="flex items-center gap-2">
                    <span className="flex size-7 shrink-0 items-center justify-center rounded-lg border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                      <Network className="size-3.5" aria-hidden="true" />
                    </span>
                    <span>Selected Payment</span>
                  </CardTitle>
                  {selectedNode && (
                    <Badge
                      variant="outline"
                      className={
                        selectedNode.is_fraud === 1
                          ? "border-red-200 bg-red-50 text-red-700"
                          : "border-green-200 bg-green-50 text-green-700"
                      }
                    >
                      {selectedNode.is_fraud === 1 ? "Confirmed Fraud" : "Safe"}
                    </Badge>
                  )}
                </div>
                <CardDescription className="mt-1">
                  {selectedNode
                    ? `Connected through ${getHumanEntityLabel(graph.entity_column)}`
                    : "Click any circle on the map or pick a well-connected payment below."}
                </CardDescription>
              </CardHeader>

              <CardContent className="flex-1 space-y-4 overflow-y-auto">
                {!selectedNode ? (
                  <div className="space-y-3">
                    <p className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
                      Most Connected Payments
                    </p>
                    <div className="space-y-2">
                      {graph.top_degree_nodes.slice(0, 7).map((hub) => (
                        <button
                          key={hub.transaction_id}
                          type="button"
                          onClick={() => setSelectedNodeId(hub.transaction_id)}
                          className="flex w-full items-center justify-between rounded-xl border border-border bg-[var(--surface-2)]/30 px-3.5 py-2.5 text-left text-[13px] transition-colors hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)]/45"
                        >
                          <div className="min-w-0">
                            <p className="truncate font-mono font-semibold text-foreground">
                              {hub.transaction_id}
                            </p>
                            <p className="text-[11.5px] text-muted-foreground">
                              {hub.connections} connected{" "}
                              {hub.connections === 1 ? "payment" : "payments"}
                            </p>
                          </div>
                          <span
                            className={cn(
                              "shrink-0 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold",
                              hub.is_fraud === 1
                                ? "border-red-200 bg-red-50 text-red-700"
                                : "border-green-200 bg-green-50 text-green-700"
                            )}
                          >
                            {hub.is_fraud === 1 ? "Fraud" : "Safe"}
                          </span>
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="grid grid-cols-2 gap-2.5">
                      <div className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-3">
                        <p className="text-[11.5px] font-medium text-muted-foreground">
                          Selected Payment ID
                        </p>
                        <p className="mt-0.5 truncate font-mono text-sm font-semibold text-foreground">
                          {selectedNode.id}
                        </p>
                      </div>
                      <div className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-3">
                        <p className="text-[11.5px] font-medium text-muted-foreground">
                          Payment Status
                        </p>
                        <p
                          className={cn(
                            "mt-0.5 text-sm font-semibold",
                            selectedNode.is_fraud === 1
                              ? "text-red-600"
                              : "text-green-700"
                          )}
                        >
                          {selectedNode.is_fraud === 1
                            ? "Confirmed Fraud"
                            : "Safe"}
                        </p>
                      </div>
                      <div className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-3">
                        <p className="text-[11.5px] font-medium text-muted-foreground">
                          Connected Payments
                        </p>
                        <p className="mt-0.5 font-mono text-sm font-semibold text-foreground">
                          {selectedNode.degree}
                        </p>
                      </div>
                      <div className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-3">
                        <p className="text-[11.5px] font-medium text-muted-foreground">
                          Shared Information
                        </p>
                        <p className="mt-0.5 truncate font-mono text-sm font-semibold text-foreground">
                          {selectedNode.entity_value ?? "—"}
                        </p>
                      </div>
                    </div>

                    <div className="rounded-xl border border-border bg-[var(--surface-2)]/25 p-3">
                      <p className="mb-2 text-[11.5px] font-semibold tracking-wide text-muted-foreground uppercase">
                        Transaction Details
                      </p>
                      {txDetailLoading ? (
                        <p className="text-xs text-muted-foreground">
                          Loading transaction attributes...
                        </p>
                      ) : selectedTxDetail ? (
                        <div className="grid grid-cols-2 gap-x-3 gap-y-1.5 text-xs">
                          {(
                            [
                              ["Amount", "TransactionAmt", true],
                              ["card1", "card1", false],
                              ["addr1", "addr1", false],
                              ["card2", "card2", false],
                              ["Time Offset", "TransactionDT", false],
                              ["Country", "addr2", false],
                            ] as const
                          ).map(([label, key, isCurrency]) => {
                            const raw = selectedTxDetail.record[key];
                            return (
                              <div
                                key={key}
                                className="flex items-center justify-between gap-2 border-b border-border/50 py-0.5"
                              >
                                <span className="text-muted-foreground">
                                  {label}
                                </span>
                                <span className="font-mono font-medium text-foreground">
                                  {raw !== undefined && raw !== null
                                    ? `${isCurrency ? "$" : ""}${formatCellValue(raw)}`
                                    : "—"}
                                </span>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <p className="text-xs text-muted-foreground">
                          Transaction record details unavailable for this node.
                        </p>
                      )}
                    </div>

                    <Link
                      href={`/explainability?dataset=${encodeURIComponent(
                        graph.dataset
                      )}&tx=${encodeURIComponent(
                        selectedNode.id
                      )}${
                        graph.entity_column !== "card1+addr1"
                          ? `&entity=${encodeURIComponent(graph.entity_column)}`
                          : ""
                      }`}
                      className={cn(
                        buttonVariants({ size: "sm" }),
                        "h-10 w-full justify-between rounded-full px-4"
                      )}
                    >
                      <span>View Explanation</span>
                      <ArrowRight className="size-3.5" aria-hidden="true" />
                    </Link>

                    <div>
                      <p className="mb-2 text-[13px] font-medium text-muted-foreground">
                        Connected Payments ({connectedNeighbors.length})
                      </p>
                      {connectedNeighbors.length === 0 ? (
                        <p className="text-sm text-muted-foreground">
                          No direct connections in this {graph.limit}-payment
                          view.
                        </p>
                      ) : (
                        <div className="flex flex-wrap gap-1.5">
                          {connectedNeighbors.slice(0, 30).map((neighbor) => (
                            <button
                              key={neighbor.nodeId}
                              type="button"
                              onClick={() => setSelectedNodeId(neighbor.nodeId)}
                              className={cn(
                                "rounded-full border px-2.5 py-1 font-mono text-xs transition-colors",
                                neighbor.isFraud === 1
                                  ? "border-red-200 bg-red-50 text-red-700 hover:bg-red-100"
                                  : "border-green-200 bg-green-50 text-green-700 hover:bg-green-100"
                              )}
                            >
                              {neighbor.nodeId}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          <GraphAnalyticsPanels
            graph={graph}
            onSelectNodeId={setSelectedNodeId}
          />
        </>
      ) : null}
    </div>
  );
}
