"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "next/navigation";
import {
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Download,
  FileJson,
  Info,
  Loader2,
  Search,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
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
import {
  DatasetSelect,
  NoDatasetEmptyState,
} from "@/components/shared/DatasetSelectBar";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { WorkspaceSkeleton } from "@/components/shared/WorkspaceSkeleton";
import { ForceGraphCanvas } from "@/components/graph/ForceGraphCanvas";
import { ExplainFeatureChart } from "@/components/explainability/ExplainFeatureChart";
import { ExplainSummaryCard } from "@/components/explainability/ExplainSummaryCard";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { ApiError, apiClient } from "@/lib/api";
import { formatCellValue } from "@/lib/chart-theme";
import { buildCsvContent, triggerFileDownload } from "@/lib/csv-export";
import {
  getHumanEntityLabel,
  getHumanFeatureLabel,
} from "@/lib/feature-labels";
import type { ExplainResponse } from "@/types/api";

function edgeKey(a: string, b: string): string {
  return a < b ? `${a}::${b}` : `${b}::${a}`;
}

export function ExplainabilityWorkspace() {
  const searchParams = useSearchParams();
  const initialDataset = searchParams.get("dataset") ?? "";
  const initialTx = searchParams.get("tx") ?? "";
  const initialEntity = searchParams.get("entity") ?? "";
  const rawSampleParam = Number(searchParams.get("sample_size"));
  const initialSampleSize =
    Number.isInteger(rawSampleParam) &&
    rawSampleParam >= 20 &&
    rawSampleParam <= 1500
      ? rawSampleParam
      : 400;

  const {
    connectionState,
    health,
    datasets,
    selectedDataset,
    setSelectedDataset,
  } = useBackendStatus();
  const availableDatasets = datasets.filter((d) => d.available);
  const modelReady = Boolean(health?.model_available && health?.model_loaded);

  const [searchText, setSearchText] = useState<string>(initialTx);
  const [fraudFilter, setFraudFilter] = useState<"all" | "fraud" | "non_fraud">(
    "all"
  );
  const [txRows, setTxRows] = useState<Record<string, unknown>[]>([]);
  const [selectedTxId, setSelectedTxId] = useState<string>(initialTx);
  const [entityColumn, setEntityColumn] = useState<string>(initialEntity);
  const [maxNeighbors, setMaxNeighbors] = useState<number>(30);
  const [sampleSize, setSampleSize] = useState<number>(initialSampleSize);
  const [topK, setTopK] = useState<number>(10);

  const [isLoadingList, setIsLoadingList] = useState(false);
  const [isExplaining, setIsExplaining] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [explainResult, setExplainResult] = useState<ExplainResponse | null>(null);
  const [detailTab, setDetailTab] = useState<"edges" | "neighbors" | "raw">(
    "neighbors"
  );
  const [showTechnicalDetails, setShowTechnicalDetails] = useState(false);

  useEffect(() => {
    if (
      initialDataset &&
      availableDatasets.some((d) => d.name === initialDataset) &&
      selectedDataset !== initialDataset
    ) {
      setSelectedDataset(initialDataset);
    }
  }, [initialDataset, availableDatasets, selectedDataset, setSelectedDataset]);

  const loadTransactionChoices = useCallback(async () => {
    if (!selectedDataset) return;
    setIsLoadingList(true);
    try {
      const res = await apiClient.listTransactions({
        dataset: selectedDataset,
        page: 1,
        pageSize: 40,
        search: searchText,
        fraudOnly:
          fraudFilter === "fraud"
            ? true
            : fraudFilter === "non_fraud"
            ? false
            : null,
      });
      setTxRows(res.items);
      if (res.items.length > 0 && res.items[0].TransactionID !== undefined) {
        setSelectedTxId((prev) => {
          if (
            prev &&
            res.items.some((r) => String(r.TransactionID) === String(prev))
          ) {
            return prev;
          }
          return String(res.items[0].TransactionID);
        });
      }
    } catch {
      // Keep manual selection editable if listing fails
    } finally {
      setIsLoadingList(false);
    }
  }, [selectedDataset, searchText, fraudFilter]);

  useEffect(() => {
    void loadTransactionChoices();
  }, [loadTransactionChoices]);

  const runExplanation = useCallback(
    async (txOverride?: string) => {
      const targetId = txOverride ?? selectedTxId;
      if (!selectedDataset || !targetId || !modelReady) return;
      setIsExplaining(true);
      setErrorMessage(null);
      try {
        const res = await apiClient.explainTransaction({
          dataset: selectedDataset,
          transaction_id: targetId,
          entity_column: entityColumn || null,
          max_neighbors: maxNeighbors,
          sample_size: sampleSize,
          top_k: topK,
        });
        setExplainResult(res);
        if (
          res.local_graph.entity_column &&
          !entityColumn &&
          res.available_entity_columns.includes(res.local_graph.entity_column)
        ) {
          setEntityColumn(res.local_graph.entity_column);
        }
      } catch (err: unknown) {
        setErrorMessage(
          err instanceof ApiError
            ? err.message
            : "Could not generate an explanation for this transaction."
        );
      } finally {
        setIsExplaining(false);
      }
    },
    [selectedDataset, selectedTxId, modelReady, entityColumn, maxNeighbors, sampleSize, topK]
  );

  // Auto-run if navigated directly with ?tx=...
  useEffect(() => {
    if (initialTx && selectedDataset && modelReady && !explainResult && !isExplaining) {
      void runExplanation(initialTx);
    }
    // Only trigger initial deep-link once when ready
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialTx, selectedDataset, modelReady]);

  const highlightedNodeIds = useMemo(() => {
    const set = new Set<string>();
    if (!explainResult) return set;
    for (const item of explainResult.important_neighbors) {
      if (
        item.neighbor_transaction_id !== null &&
        item.neighbor_transaction_id !== undefined
      ) {
        set.add(String(item.neighbor_transaction_id));
      }
    }
    return set;
  }, [explainResult]);

  const highlightedEdgeKeys = useMemo(() => {
    const set = new Set<string>();
    if (!explainResult) return set;
    for (const edge of explainResult.edge_importance) {
      if (
        edge.source_transaction_id !== null &&
        edge.source_transaction_id !== undefined &&
        edge.target_transaction_id !== null &&
        edge.target_transaction_id !== undefined
      ) {
        set.add(
          edgeKey(
            String(edge.source_transaction_id),
            String(edge.target_transaction_id)
          )
        );
      }
    }
    return set;
  }, [explainResult]);

  const handleExportCsv = () => {
    if (!explainResult) return;
    const rows: Record<string, unknown>[] = [];

    rows.push({
      section: "prediction",
      key: "classification",
      value: explainResult.prediction.label,
      score: explainResult.prediction.fraud_probability,
    });
    for (const f of explainResult.feature_importance) {
      rows.push({
        section: "feature_importance",
        key: f.feature_name,
        value: explainResult.transaction_features[f.feature_name] ?? "",
        score: f.importance,
      });
    }
    for (const e of explainResult.edge_importance) {
      rows.push({
        section: "edge_importance",
        key: `${e.source_transaction_id ?? `node_${e.source_node}`} -> ${
          e.target_transaction_id ?? `node_${e.target_node}`
        }`,
        value: `${e.source_node}->${e.target_node}`,
        score: e.importance,
      });
    }
    for (const n of explainResult.important_neighbors) {
      rows.push({
        section: "important_neighbor",
        key: String(
          n.neighbor_transaction_id ?? `node_${n.neighbor_node}`
        ),
        value: `node_${n.neighbor_node}`,
        score: n.importance,
      });
    }

    const csv = buildCsvContent(["section", "key", "value", "score"], rows);
    triggerFileDownload(
      csv,
      `transaction_explanation_${String(explainResult.transaction_id)}.csv`
    );
  };

  const handleExportJson = () => {
    if (!explainResult) return;
    triggerFileDownload(
      JSON.stringify(explainResult, null, 2),
      `transaction_explanation_${String(explainResult.transaction_id)}.json`,
      "application/json;charset=utf-8;"
    );
  };

  if (connectionState === "checking" && datasets.length === 0) {
    return (
      <div className="flex h-52 items-center justify-center rounded-xl border border-border bg-card text-sm text-muted-foreground">
        <Loader2 className="mr-2 size-4 animate-spin" />
        Checking AI engine and data files...
      </div>
    );
  }

  if (connectionState === "disconnected" && datasets.length === 0) {
    return (
      <ErrorBanner
        title="Server is Offline"
        message="Please start the FinGuard AI server to see why transactions were flagged."
      />
    );
  }

  if (availableDatasets.length === 0) {
    return <NoDatasetEmptyState />;
  }

  const isPredFraud =
    explainResult?.prediction.predicted_class === 1 ||
    explainResult?.prediction.label === "Fraud";

  return (
    <div className="space-y-5">
      {/* Controls Card */}
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-3.5">
          <CardTitle>Pick a Payment to Explain</CardTitle>
          <CardDescription className="mt-0.5">
            Choose a payment below to view its status, what influenced the
            decision, and which related payments are connected.
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <DatasetSelect
              datasets={datasets}
              value={selectedDataset}
              onChange={(nextDs) => {
                setSelectedDataset(nextDs);
                setExplainResult(null);
                setErrorMessage(null);
                setEntityColumn("");
                setSelectedTxId("");
              }}
              disabled={isExplaining}
            />

            <div className="space-y-1.5">
              <label
                htmlFor="explain-search"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Find by Payment ID
              </label>
              <div className="relative">
                <Search
                  className="pointer-events-none absolute top-3 left-3 size-4 text-muted-foreground"
                  aria-hidden="true"
                />
                <input
                  id="explain-search"
                  type="text"
                  value={searchText}
                  onChange={(e) => setSearchText(e.target.value)}
                  placeholder="e.g. 2987000"
                  className="fg-input pr-3 pl-9 font-mono"
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="explain-filter"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Filter Records
              </label>
              <select
                id="explain-filter"
                value={fraudFilter}
                onChange={(e) =>
                  setFraudFilter(
                    e.target.value as "all" | "fraud" | "non_fraud"
                  )
                }
                className="fg-select"
              >
                <option value="all">All Records</option>
                <option value="fraud">Confirmed Fraud Only</option>
                <option value="non_fraud">Safe Records Only</option>
              </select>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="explain-tx-select"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Choose Payment ({txRows.length})
              </label>
              <select
                id="explain-tx-select"
                value={selectedTxId}
                onChange={(e) => setSelectedTxId(e.target.value)}
                disabled={isLoadingList || txRows.length === 0}
                className="fg-select font-mono"
              >
                {txRows.length === 0 ? (
                  <option value={selectedTxId}>
                    {selectedTxId || "No matches"}
                  </option>
                ) : (
                  <>
                    {selectedTxId &&
                      !txRows.some(
                        (r) => String(r.TransactionID) === String(selectedTxId)
                      ) && (
                        <option value={selectedTxId}>
                          {selectedTxId} (Selected)
                        </option>
                      )}
                    {txRows.map((row, idx) => {
                      const id = String(row.TransactionID ?? idx);
                      const lbl =
                        row.isFraud === 1
                          ? " [Fraud]"
                          : row.isFraud === 0
                          ? " [Safe]"
                          : "";
                      return (
                        <option key={id} value={id}>
                          {id}
                          {lbl}
                        </option>
                      );
                    })}
                  </>
                )}
              </select>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <div className="space-y-1.5">
              <label
                htmlFor="explain-entity"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Group Related Payments By
              </label>
              <select
                id="explain-entity"
                value={entityColumn}
                onChange={(e) => setEntityColumn(e.target.value)}
                disabled={isExplaining}
                className="fg-select"
              >
                <option value="">Automatic (Default)</option>
                {(
                  explainResult?.available_entity_columns ?? [
                    "card1",
                    "card2",
                    "card3",
                    "card5",
                    "addr1",
                    "addr2",
                  ]
                ).map((col) => (
                  <option key={col} value={col}>
                    {getHumanEntityLabel(col)}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="explain-sample-size"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Comparison Group Size
              </label>
              <select
                id="explain-sample-size"
                value={sampleSize}
                onChange={(e) => setSampleSize(Number(e.target.value))}
                disabled={isExplaining}
                className="fg-select"
              >
                <option value={200}>200 payments (Fastest)</option>
                {![200, 400, 800, 1200].includes(sampleSize) && (
                  <option value={sampleSize}>
                    {sampleSize.toLocaleString()} payments (Matched)
                  </option>
                )}
                <option value={400}>400 payments (Default)</option>
                <option value={800}>800 payments</option>
                <option value={1200}>1,200 payments (Matches Check Fraud)</option>
              </select>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="explain-neighbors"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Max Related Payments
              </label>
              <select
                id="explain-neighbors"
                value={maxNeighbors}
                onChange={(e) => setMaxNeighbors(Number(e.target.value))}
                disabled={isExplaining}
                className="fg-select"
              >
                {[10, 20, 30, 50, 80, 100].map((v) => (
                  <option key={v} value={v}>
                    Up to {v} payments
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-1.5">
              <label
                htmlFor="explain-topk"
                className="block text-[13px] font-medium text-muted-foreground"
              >
                Details Shown
              </label>
              <select
                id="explain-topk"
                value={topK}
                onChange={(e) => setTopK(Number(e.target.value))}
                disabled={isExplaining}
                className="fg-select"
              >
                {[5, 10, 14].map((v) => (
                  <option key={v} value={v}>
                    Top {v}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 pt-1">
            <Button
              type="button"
              onClick={() => void runExplanation()}
              disabled={!modelReady || !selectedTxId || isExplaining}
              className="h-10 rounded-full px-5"
            >
              {isExplaining ? (
                <Loader2 className="size-4 animate-spin" aria-hidden="true" />
              ) : (
                <Sparkles className="size-4" aria-hidden="true" />
              )}
              <span>
                {isExplaining
                  ? "Finding Decision Reasons..."
                  : "Explain This Decision"}
              </span>
            </Button>

            {explainResult && (
              <>
                <Button
                  type="button"
                  variant="outline"
                  onClick={handleExportCsv}
                  className="h-10 rounded-full px-4"
                >
                  <Download className="size-3.5" aria-hidden="true" />
                  <span>Download Report (CSV)</span>
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={handleExportJson}
                  className="h-10 rounded-full px-4"
                >
                  <FileJson className="size-3.5" aria-hidden="true" />
                  <span>Download Data (JSON)</span>
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {!modelReady && (
        <ErrorBanner
          title="AI Detection Engine Unavailable"
          message={
            health?.model_error ??
            "The trained fraud detection model file could not be loaded on the server."
          }
        />
      )}

      {errorMessage && (
        <ErrorBanner
          title="Could Not Load Reasons"
          message={errorMessage}
          onRetry={() => void runExplanation()}
        />
      )}

      {isExplaining && !explainResult ? (
        <WorkspaceSkeleton
          message={`Analyzing payment ${selectedTxId}...`}
          kpiCount={4}
        />
      ) : explainResult ? (
        <div className="space-y-5">
          {/* Prediction Result Header */}
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            <KpiCard
              label="Payment Status"
              value={isPredFraud ? "Suspicious" : "Safe"}
              subtext={`Risk: ${isPredFraud ? "High Risk" : "Low Risk"}`}
              tone={isPredFraud ? "fraud" : "mint"}
              icon={isPredFraud ? ShieldAlert : CheckCircle2}
              className="shadow-none"
            />
            <KpiCard
              label="Fraud Risk"
              value={`${(explainResult.prediction.fraud_probability * 100).toFixed(2)}%`}
              subtext={`Safe Confidence: ${(
                explainResult.prediction.non_fraud_probability * 100
              ).toFixed(2)}%`}
              tone={isPredFraud ? "fraud" : "default"}
              className="shadow-none"
            />
            <KpiCard
              label="Payment ID"
              value={String(explainResult.transaction_id)}
              subtext={`Actual Record: ${
                explainResult.actual_label === 1
                  ? "Fraud"
                  : explainResult.actual_label === 0
                  ? "Safe"
                  : "N/A"
              }`}
              tone="sky"
              className="shadow-none"
            />
            <KpiCard
              label="Related Payments"
              value={`${explainResult.local_graph.local_nodes} payments`}
              subtext={`${explainResult.local_graph.local_edges} links · ${explainResult.local_graph.local_fraud_nodes} fraud`}
              className="shadow-none"
            />
          </div>

          <ExplainSummaryCard
            explain={explainResult}
            modelMetadata={health?.model_metadata ?? null}
            sampleSize={sampleSize}
          />

          <ExplainFeatureChart
            features={explainResult.feature_importance}
            rawFeatures={explainResult.transaction_features}
          />

          {/* Related Payments Map */}
          <Card className="border-border/90 bg-[var(--surface)] shadow-none">
            <CardHeader className="border-b border-border/70 pb-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <CardTitle>
                    Related Payments Map (
                    {getHumanEntityLabel(explainResult.local_graph.entity_column)}
                    {explainResult.local_graph.entity_value
                      ? `: ${explainResult.local_graph.entity_value}`
                      : ""}
                    )
                  </CardTitle>
                  <CardDescription className="mt-0.5">
                    Visualizes payments linked to your selected transaction.
                    Click any circle to inspect that payment.
                  </CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent className="space-y-3">
              {explainResult.local_graph.nodes.length === 0 ? (
                <p className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-6 text-center text-sm text-muted-foreground">
                  No related transactions were found for this payment in the
                  selected sample.
                </p>
              ) : (
                <>
                  <ForceGraphCanvas
                    nodes={explainResult.local_graph.nodes}
                    links={explainResult.local_graph.links}
                    layout="spring"
                    colorScheme="semantic"
                    targetNodeId={String(explainResult.transaction_id)}
                    highlightedNodeIds={highlightedNodeIds}
                    highlightedEdgeKeys={highlightedEdgeKeys}
                    showLabels={explainResult.local_graph.nodes.length <= 20}
                    height={320}
                    onSelectNode={(id) => {
                      if (id && id !== String(explainResult.transaction_id)) {
                        setSelectedTxId(id);
                        void runExplanation(id);
                      }
                    }}
                  />
                  <div className="flex items-start gap-2 rounded-xl border border-border bg-[var(--surface-2)]/35 px-3.5 py-2.5 text-xs text-muted-foreground">
                    <Info
                      className="mt-0.5 size-4 shrink-0 text-[var(--accent-strong)]"
                      aria-hidden="true"
                    />
                    <span>
                      Each circle represents a payment that shares the same{" "}
                      <strong className="text-foreground">
                        {getHumanEntityLabel(
                          explainResult.local_graph.entity_column
                        )}
                      </strong>{" "}
                      with the selected payment.{" "}
                      <strong className="text-green-700">Green circles</strong>{" "}
                      are safe payments,{" "}
                      <strong className="text-red-600">red circles</strong> are
                      confirmed fraud cases, and the{" "}
                      <strong className="text-amber-700">gold-ringed circle</strong>{" "}
                      highlights the payment currently being explained.
                    </span>
                  </div>
                </>
              )}
            </CardContent>
          </Card>

          {/* Connected Payments Table & Details */}
          <Card className="border-border/90 bg-[var(--surface)] shadow-none">
            <CardHeader className="border-b border-border/70 pb-3.5">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <CardTitle>
                    Connected Payments &amp; Recorded Details
                  </CardTitle>
                  <CardDescription className="mt-0.5">
                    Review related payments and all recorded values for this
                    transaction.
                  </CardDescription>
                </div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <SegmentedTabs
                    items={[
                      {
                        id: "neighbors",
                        label: "Key Linked Payments",
                        count: explainResult.important_neighbors.length,
                      },
                      {
                        id: "edges",
                        label: "Strongest Connections",
                        count: explainResult.edge_importance.length,
                      },
                      {
                        id: "raw",
                        label: "All Payment Values",
                        count: Object.keys(explainResult.transaction_features)
                          .length,
                      },
                    ]}
                    value={detailTab}
                    onChange={setDetailTab}
                    roleMode="button"
                    ariaLabel="Payment details tabs"
                  />
                  <button
                    type="button"
                    onClick={() => setShowTechnicalDetails((prev) => !prev)}
                    aria-expanded={showTechnicalDetails}
                    className="inline-flex items-center gap-1.5 rounded-full border border-border bg-[var(--surface-2)]/45 px-3 py-1.5 text-xs font-semibold text-foreground/80 transition-colors hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)] hover:text-[var(--accent-deep)]"
                  >
                    <span>View Technical Details</span>
                    {showTechnicalDetails ? (
                      <ChevronUp className="size-3.5" aria-hidden="true" />
                    ) : (
                      <ChevronDown className="size-3.5" aria-hidden="true" />
                    )}
                  </button>
                </div>
              </div>
            </CardHeader>

            <CardContent>
              {detailTab === "neighbors" && (
                <>
                  {explainResult.important_neighbors.length === 0 ? (
                    <p className="rounded-xl border border-border bg-[var(--surface-2)]/35 p-4 text-center text-sm text-muted-foreground">
                      This payment has no linked transactions with measurable
                      influence in the {sampleSize.toLocaleString()}-payment
                      sample.
                    </p>
                  ) : (
                    <div className="max-h-72 overflow-auto rounded-xl border border-border">
                      <Table>
                        <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85">
                          <TableRow>
                            <TableHead>Payment ID</TableHead>
                            {showTechnicalDetails && (
                              <TableHead className="text-right">
                                Internal Index
                              </TableHead>
                            )}
                            <TableHead className="text-right">
                              Connection Strength
                            </TableHead>
                            <TableHead className="text-right">
                              View Details
                            </TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {explainResult.important_neighbors.map((item) => {
                            const txId = item.neighbor_transaction_id;
                            return (
                              <TableRow key={item.neighbor_node}>
                                <TableCell className="font-mono font-medium">
                                  {txId !== null && txId !== undefined
                                    ? String(txId)
                                    : `Payment #${item.neighbor_node}`}
                                </TableCell>
                                {showTechnicalDetails && (
                                  <TableCell className="text-right font-mono text-muted-foreground">
                                    {item.neighbor_node}
                                  </TableCell>
                                )}
                                <TableCell className="text-right font-mono font-semibold text-[var(--accent-deep)]">
                                  {item.importance.toFixed(4)}
                                </TableCell>
                                <TableCell className="text-right">
                                  {txId !== null && txId !== undefined && (
                                    <button
                                      type="button"
                                      onClick={() => {
                                        setSelectedTxId(String(txId));
                                        void runExplanation(String(txId));
                                      }}
                                      className="rounded-full border border-[var(--color-9)]/50 bg-[var(--accent-soft)]/60 px-3 py-1 text-[12.5px] font-semibold text-[var(--accent-deep)] transition-colors hover:border-[var(--accent-strong)] hover:bg-[var(--accent-soft)]"
                                    >
                                      View Details
                                    </button>
                                  )}
                                </TableCell>
                              </TableRow>
                            );
                          })}
                        </TableBody>
                      </Table>
                    </div>
                  )}
                </>
              )}

              {detailTab === "edges" && (
                <div className="max-h-72 overflow-auto rounded-xl border border-border">
                  <Table>
                    <TableHeader className="sticky top-0 z-10 bg-[var(--surface-2)]/85">
                      <TableRow>
                        <TableHead>From Payment</TableHead>
                        <TableHead>To Payment</TableHead>
                        {showTechnicalDetails && (
                          <TableHead className="text-right">
                            Internal Link
                          </TableHead>
                        )}
                        <TableHead className="text-right">
                          Connection Strength
                        </TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {explainResult.edge_importance.map((edge, idx) => (
                        <TableRow
                          key={`${edge.source_node}-${edge.target_node}-${idx}`}
                        >
                          <TableCell className="font-mono">
                            {edge.source_transaction_id ??
                              `Payment #${edge.source_node}`}
                          </TableCell>
                          <TableCell className="font-mono">
                            {edge.target_transaction_id ??
                              `Payment #${edge.target_node}`}
                          </TableCell>
                          {showTechnicalDetails && (
                            <TableCell className="text-right font-mono text-muted-foreground">
                              {edge.source_node} → {edge.target_node}
                            </TableCell>
                          )}
                          <TableCell className="text-right font-mono font-semibold text-[var(--accent-deep)]">
                            {edge.importance.toFixed(4)}
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </div>
              )}

              {detailTab === "raw" && (
                <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4 lg:grid-cols-5">
                  {Object.entries(explainResult.transaction_features).map(
                    ([k, v]) => (
                      <div
                        key={k}
                        className="rounded-xl border border-border bg-[var(--surface-2)]/35 px-3 py-2.5"
                      >
                        <p className="truncate text-xs font-medium text-muted-foreground">
                          {getHumanFeatureLabel(k)}
                        </p>
                        {showTechnicalDetails && (
                          <p className="truncate font-mono text-[10.5px] text-muted-foreground/80">
                            {k}
                          </p>
                        )}
                        <p className="mt-0.5 truncate font-mono text-[13px] font-semibold text-foreground">
                          {formatCellValue(v)}
                        </p>
                      </div>
                    )
                  )}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      ) : null}
    </div>
  );
}
