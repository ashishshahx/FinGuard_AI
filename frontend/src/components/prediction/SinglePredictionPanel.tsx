"use client";

import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react";
import {
  CreditCard,
  Laptop,
  Loader2,
  MapPin,
  RotateCcw,
  Search,
  ShieldCheck,
  Sparkles,
  Wallet,
} from "lucide-react";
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
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { PredictionResultCard } from "@/components/prediction/PredictionResultCard";
import { ApiError, apiClient } from "@/lib/api";
import { formatCellValue } from "@/lib/chart-theme";
import { cn } from "@/lib/utils";
import type {
  ModelMetadata,
  SinglePredictResponse,
  TransactionDetailResponse,
} from "@/types/api";

interface SinglePredictionPanelProps {
  dataset: string;
  modelReady: boolean;
  modelMetadata: ModelMetadata | null;
  initialTxId?: string;
  initialInputMode?: SingleInputMode;
}

type SingleInputMode = "lookup" | "custom";

const FRIENDLY_LABELS: Record<string, string> = {
  TransactionAmt: "Payment Amount ($)",
  TransactionDT: "Time Offset (sec)",
  card1: "Primary Card ID",
  card2: "Card Network Code",
  card3: "Issuer Country Code",
  card5: "Card Sub-Type Code",
  addr1: "Billing Area Code",
  addr2: "Billing Country Code",
  TransactionHour: "Hour of Day",
  TransactionDay: "Day Number",
  TransactionAmtLog: "Scaled Amount",
  ProductCD_freq: "Product Popularity",
  card4_freq: "Card Brand Share",
  card6_freq: "Card Category Share",
  P_emaildomain_freq: "Buyer Email Share",
  R_emaildomain_freq: "Receiver Email Share",
  DeviceType_freq: "Device Type Share",
  DeviceInfo_freq: "Device Model Share",
};

const FEATURE_HINTS: Record<string, string> = {
  TransactionAmt: "Transaction total in USD (e.g. 125.00)",
  TransactionDT: "Elapsed time offset in seconds",
  card1: "Primary payment card identifier",
  card2: "3-digit card issuer or network code",
  card3: "Numeric country code of card issuer",
  card5: "Numeric card sub-type identifier",
  addr1: "Billing ZIP/area code used for payment links",
  addr2: "Numeric billing country code",
  TransactionAmtLog: "Log-scaled payment amount used by model",
  ProductCD_freq: "Product category frequency score (0 to 1)",
  card4_freq: "Card brand frequency share (0 to 1)",
  card6_freq: "Debit or credit category share (0 to 1)",
  P_emaildomain_freq: "Buyer email domain frequency (0 to 1)",
  R_emaildomain_freq: "Receiver email domain frequency (0 to 1)",
  DeviceType_freq: "Device type frequency share (0 to 1)",
  DeviceInfo_freq: "Device model frequency share (0 to 1)",
};

const FEATURE_GROUPS = [
  {
    id: "payment",
    title: "Payment Information",
    icon: CreditCard,
    columns: ["TransactionAmt", "TransactionAmtLog", "ProductCD_freq"],
  },
  {
    id: "card",
    title: "Card Information",
    icon: Wallet,
    columns: ["card2", "card3", "card5", "card4_freq", "card6_freq"],
  },
  {
    id: "billing",
    title: "Billing Information",
    icon: MapPin,
    columns: ["addr1", "addr2"],
  },
  {
    id: "device_email",
    title: "Device & Email Information",
    icon: Laptop,
    columns: [
      "P_emaildomain_freq",
      "R_emaildomain_freq",
      "DeviceType_freq",
      "DeviceInfo_freq",
    ],
  },
] as const;

export function SinglePredictionPanel({
  dataset,
  modelReady,
  modelMetadata,
  initialTxId = "",
  initialInputMode = "lookup",
}: SinglePredictionPanelProps) {
  const [inputMode, setInputMode] = useState<SingleInputMode>(initialInputMode);

  useEffect(() => {
    setInputMode(initialInputMode);
  }, [initialInputMode]);

  // Lookup state
  const [searchText, setSearchText] = useState(initialTxId);
  const [fraudFilter, setFraudFilter] = useState<"all" | "fraud" | "non_fraud">(
    "all"
  );
  const [txRows, setTxRows] = useState<Record<string, unknown>[]>([]);
  const [txLoading, setTxLoading] = useState(false);
  const [txError, setTxError] = useState<string | null>(null);
  const [selectedTxId, setSelectedTxId] = useState<string>(initialTxId);
  const [txDetail, setTxDetail] = useState<TransactionDetailResponse | null>(
    null
  );
  const [sampleSize, setSampleSize] = useState<number>(1200);

  // Custom feature form state
  const featureColumns = useMemo(
    () => modelMetadata?.feature_columns ?? [],
    [modelMetadata]
  );
  const groupedFeatureSections = useMemo(() => {
    const availableSet = new Set(featureColumns);
    const assignedSet = new Set<string>();
    const sections = FEATURE_GROUPS.map((group) => {
      const cols = group.columns.filter((col) => {
        if (!availableSet.has(col)) return false;
        assignedSet.add(col);
        return true;
      });
      return { ...group, cols };
    }).filter((g) => g.cols.length > 0);

    const remaining = featureColumns.filter((col) => !assignedSet.has(col));
    if (remaining.length > 0) {
      sections.push({
        id: "other",
        title: "Additional Details",
        icon: CreditCard,
        columns: remaining as unknown as readonly string[],
        cols: remaining,
      } as unknown as (typeof sections)[number]);
    }
    return sections;
  }, [featureColumns]);
  const [featureValues, setFeatureValues] = useState<Record<string, string>>(
    {}
  );
  const [formError, setFormError] = useState<string | null>(null);

  // Prediction state
  const [predicting, setPredicting] = useState(false);
  const [predictError, setPredictError] = useState<string | null>(null);
  const [result, setResult] = useState<SinglePredictResponse | null>(null);
  const [resultFromDataset, setResultFromDataset] = useState(false);

  const loadTransactions = useCallback(async () => {
    if (!dataset) return;
    setTxLoading(true);
    setTxError(null);
    try {
      const res = await apiClient.listTransactions({
        dataset,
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
          const exists = res.items.some(
            (r) => String(r.TransactionID) === String(prev)
          );
          return exists ? prev : String(res.items[0].TransactionID);
        });
      } else {
        setSelectedTxId("");
      }
    } catch (err: unknown) {
      setTxError(
        err instanceof ApiError
          ? err.message
          : "Failed to load transaction records."
      );
    } finally {
      setTxLoading(false);
    }
  }, [dataset, searchText, fraudFilter]);

  useEffect(() => {
    setResult(null);
    setPredictError(null);
  }, [dataset]);

  useEffect(() => {
    void loadTransactions();
  }, [loadTransactions]);

  useEffect(() => {
    if (!dataset || !selectedTxId) {
      setTxDetail(null);
      return;
    }
    let active = true;
    apiClient
      .getTransactionDetail(selectedTxId, dataset)
      .then((res) => {
        if (active) setTxDetail(res);
      })
      .catch(() => {
        if (active) setTxDetail(null);
      });
    return () => {
      active = false;
    };
  }, [dataset, selectedTxId]);

  useEffect(() => {
    if (featureColumns.length === 0) return;
    setFeatureValues((prev) => {
      const next: Record<string, string> = {};
      for (const col of featureColumns) {
        next[col] = prev[col] ?? "";
      }
      return next;
    });
  }, [featureColumns]);

  const handleLoadSampleIntoForm = () => {
    const sourceRow = txDetail?.record ?? txRows[0];
    if (!sourceRow) {
      setFormError("No sample row is currently loaded from the dataset.");
      return;
    }
    const next: Record<string, string> = {};
    for (const col of featureColumns) {
      const val = sourceRow[col];
      next[col] =
        val !== undefined && val !== null && !Number.isNaN(Number(val))
          ? String(val)
          : "0";
    }
    setFeatureValues(next);
    setFormError(null);
  };

  const handleReset = () => {
    setResult(null);
    setPredictError(null);
    setFormError(null);
    if (inputMode === "custom") {
      const empty: Record<string, string> = {};
      for (const col of featureColumns) empty[col] = "";
      setFeatureValues(empty);
    }
  };

  const handleRunLookupPrediction = async () => {
    if (!selectedTxId || predicting) return;
    setPredicting(true);
    setPredictError(null);
    try {
      const res = await apiClient.predictSingle({
        dataset,
        transaction_id: selectedTxId,
        sample_size: sampleSize,
      });
      setResult(res);
      setResultFromDataset(true);
    } catch (err: unknown) {
      setPredictError(
        err instanceof ApiError ? err.message : "Single prediction failed."
      );
    } finally {
      setPredicting(false);
    }
  };

  const handleSubmitCustomForm = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (predicting) return;

    if (featureColumns.length === 0) {
      setFormError("Model details are not ready yet.");
      return;
    }

    const parsed: Record<string, number> = {};
    for (const col of featureColumns) {
      const label = FRIENDLY_LABELS[col] ? `${FRIENDLY_LABELS[col]} (${col})` : col;
      const raw = (featureValues[col] ?? "").trim();
      if (!raw) {
        setFormError(`${label} is required.`);
        return;
      }
      const num = Number(raw);
      if (!Number.isFinite(num)) {
        setFormError(`${label} must be a valid finite number.`);
        return;
      }
      parsed[col] = num;
    }

    setFormError(null);
    setPredictError(null);
    setPredicting(true);
    try {
      const res = await apiClient.predictCustom({
        dataset,
        features: parsed,
        sample_size: sampleSize,
      });
      setResult(res);
      setResultFromDataset(false);
    } catch (err: unknown) {
      setPredictError(
        err instanceof ApiError
          ? err.message
          : "Could not check this custom payment."
      );
    } finally {
      setPredicting(false);
    }
  };

  const relationshipCols = useMemo(
    () => new Set(modelMetadata?.relationship_columns ?? []),
    [modelMetadata]
  );

  return (
    <div className="grid gap-5 xl:grid-cols-[minmax(0,1.22fr)_minmax(340px,0.78fr)] xl:items-start">
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <CardTitle>Check a Single Payment</CardTitle>
              <CardDescription>
                Select an existing transaction from{" "}
                <span className="font-mono text-foreground">{dataset}</span> or
                enter {featureColumns.length} custom feature values.
              </CardDescription>
            </div>
            <SegmentedTabs
              items={[
                { id: "lookup", label: "Pick From Dataset" },
                { id: "custom", label: "Enter Custom Values" },
              ]}
              value={inputMode}
              onChange={setInputMode}
              roleMode="button"
              ariaLabel="Check mode"
            />
          </div>
        </CardHeader>

        <CardContent className="space-y-4">
          {inputMode === "lookup" ? (
            <>
              <div className="grid gap-3 sm:grid-cols-3">
                <div className="space-y-1.5">
                  <label
                    htmlFor="tx-search"
                    className="block text-[13px] font-medium text-muted-foreground"
                  >
                    Find by Transaction ID
                  </label>
                  <div className="relative">
                    <Search
                      className="pointer-events-none absolute top-3 left-3 size-4 text-muted-foreground"
                      aria-hidden="true"
                    />
                    <input
                      id="tx-search"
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
                    htmlFor="tx-label-filter"
                    className="block text-[13px] font-medium text-muted-foreground"
                  >
                    Filter Records
                  </label>
                  <select
                    id="tx-label-filter"
                    value={fraudFilter}
                    onChange={(e) =>
                      setFraudFilter(
                        e.target.value as "all" | "fraud" | "non_fraud"
                      )
                    }
                    className="fg-select"
                  >
                    <option value="all">All Records</option>
                    <option value="fraud">Known Fraud Only</option>
                    <option value="non_fraud">Safe Records Only</option>
                  </select>
                </div>

                <div className="space-y-1.5">
                  <label
                    htmlFor="tx-graph-sample"
                    className="block text-[13px] font-medium text-muted-foreground"
                  >
                    Comparison Group Size
                  </label>
                  <select
                    id="tx-graph-sample"
                    value={sampleSize}
                    onChange={(e) => setSampleSize(Number(e.target.value))}
                    className="fg-select"
                  >
                    {[300, 600, 1200, 2500, 5000].map((val) => (
                      <option key={val} value={val}>
                        {val.toLocaleString()} payments
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {txError && <ErrorBanner message={txError} />}

              <div className="space-y-1.5">
                <label
                  htmlFor="tx-select"
                  className="block text-[13px] font-medium text-muted-foreground"
                >
                  Choose Payment ({txRows.length} loaded — click a row or pick below)
                </label>
                <select
                  id="tx-select"
                  value={selectedTxId}
                  onChange={(e) => setSelectedTxId(e.target.value)}
                  disabled={txLoading || txRows.length === 0}
                  className="fg-select font-mono"
                >
                  {txRows.length === 0 ? (
                    <option value="">No matching transactions</option>
                  ) : (
                    txRows.map((row, idx) => {
                      const id = String(row.TransactionID ?? idx);
                      const amt =
                        row.TransactionAmt !== undefined
                          ? `Amt: ${formatCellValue(row.TransactionAmt)}`
                          : "";
                      const lbl =
                        row.isFraud !== undefined
                          ? row.isFraud === 1
                            ? "[Recorded: Fraud]"
                            : "[Recorded: Safe]"
                          : "";
                      return (
                        <option key={id} value={id}>
                          ID {id} {amt ? `· ${amt}` : ""} {lbl}
                        </option>
                      );
                    })
                  )}
                </select>
              </div>

              {txRows.length > 0 && (
                <div className="max-h-52 overflow-auto rounded-lg border border-border">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>ID</TableHead>
                        <TableHead className="text-right">Amount</TableHead>
                        <TableHead className="text-right">card1</TableHead>
                        <TableHead className="text-right">Recorded</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {txRows.slice(0, 15).map((row, idx) => {
                        const id = String(row.TransactionID ?? idx);
                        const isSelected = id === selectedTxId;
                        const isFraudRow = row.isFraud === 1;
                        return (
                          <TableRow
                            key={id}
                            data-state={isSelected ? "selected" : undefined}
                            onClick={() => setSelectedTxId(id)}
                            className="cursor-pointer"
                          >
                            <TableCell className="font-mono font-semibold text-foreground">
                              {id}
                            </TableCell>
                            <TableCell className="text-right font-mono">
                              {row.TransactionAmt !== undefined
                                ? `$${formatCellValue(row.TransactionAmt)}`
                                : "—"}
                            </TableCell>
                            <TableCell className="text-right font-mono text-muted-foreground">
                              {formatCellValue(row.card1)}
                            </TableCell>
                            <TableCell className="text-right">
                              {row.isFraud === 1 || row.isFraud === 0 ? (
                                <span
                                  className={cn(
                                    "font-medium",
                                    isFraudRow
                                      ? "text-[var(--status-fraud)]"
                                      : "text-[var(--status-non-fraud)]"
                                  )}
                                >
                                  {isFraudRow ? "Fraud" : "Safe"}
                                </span>
                              ) : (
                                "—"
                              )}
                            </TableCell>
                          </TableRow>
                        );
                      })}
                    </TableBody>
                  </Table>
                </div>
              )}

              {txDetail && (
                <div className="rounded-xl border border-border bg-surface-subtle p-3.5">
                  <div className="mb-2.5 flex items-center justify-between gap-2">
                    <p className="text-[13px] font-semibold text-foreground">
                      Selected Payment Attributes
                    </p>
                    <Badge variant="outline" className="font-mono text-xs">
                      {Object.keys(txDetail.record).length} fields
                    </Badge>
                  </div>
                  <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-4">
                    {Object.entries(txDetail.record).map(([key, val]) => (
                      <div
                        key={key}
                        className="rounded-md border border-border/70 bg-card px-2.5 py-1.5"
                      >
                        <p className="truncate font-mono text-xs text-muted-foreground">
                          {key}
                        </p>
                        <p className="truncate font-mono text-[13px] font-medium text-foreground">
                          {formatCellValue(val)}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex flex-wrap items-center gap-2.5 pt-1">
                <Button
                  type="button"
                  onClick={() => void handleRunLookupPrediction()}
                  disabled={!modelReady || !selectedTxId || predicting}
                  className="h-10 rounded-full px-5"
                >
                  {predicting && (
                    <Loader2
                      className="size-4 animate-spin"
                      aria-hidden="true"
                    />
                  )}
                  <span>
                    {predicting ? "Checking Fraud Risk..." : "Check Fraud Risk"}
                  </span>
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={handleReset}
                  disabled={predicting}
                  className="h-10 rounded-full px-4"
                >
                  <RotateCcw className="size-3.5" aria-hidden="true" />
                  <span>Clear Result</span>
                </Button>
              </div>
            </>
          ) : (
            <form onSubmit={handleSubmitCustomForm} className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-border bg-[var(--accent-soft)]/35 px-4 py-3 text-[13px]">
                <span className="text-muted-foreground">
                  Enter payment details below, or click{" "}
                  <strong className="text-foreground">Fill Example Values</strong>{" "}
                  to test immediately.
                </span>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={handleLoadSampleIntoForm}
                  className="rounded-full"
                >
                  <Sparkles className="size-3.5 text-[var(--accent-strong)]" aria-hidden="true" />
                  <span>Fill Example Values</span>
                </Button>
              </div>

              <div className="space-y-4">
                {groupedFeatureSections.map((group) => {
                  const GroupIcon = group.icon;
                  return (
                    <div
                      key={group.id}
                      className="space-y-3.5 rounded-2xl border border-border/85 bg-[var(--surface-2)]/30 p-4 sm:p-5"
                    >
                      <div className="flex items-center justify-between gap-2 border-b border-border/70 pb-2.5">
                        <div className="flex items-center gap-2.5">
                          <span className="flex size-7 shrink-0 items-center justify-center rounded-lg border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                            <GroupIcon className="size-3.5" aria-hidden="true" />
                          </span>
                          <h3 className="text-[14px] font-semibold text-foreground">
                            {group.title}
                          </h3>
                        </div>
                        <span className="font-mono text-[11px] text-muted-foreground">
                          {group.cols.length}{" "}
                          {group.cols.length === 1 ? "field" : "fields"}
                        </span>
                      </div>

                      <div className="grid gap-x-4 gap-y-3.5 sm:grid-cols-2">
                        {group.cols.map((col) => (
                          <div key={col} className="space-y-1.5">
                            <label
                              htmlFor={`custom-feat-${col}`}
                              className="flex items-center justify-between gap-2 text-[13px]"
                            >
                              <span className="truncate font-semibold text-foreground">
                                {FRIENDLY_LABELS[col] ?? col}
                              </span>
                              {relationshipCols.has(col) && (
                                <span className="shrink-0 rounded-full bg-[var(--accent-soft)] px-2 py-0.5 text-[10.5px] font-semibold text-[var(--accent-deep)]">
                                  Shared link
                                </span>
                              )}
                            </label>
                            <input
                              id={`custom-feat-${col}`}
                              type="number"
                              step="any"
                              value={featureValues[col] ?? ""}
                              onChange={(e) =>
                                setFeatureValues((prev) => ({
                                  ...prev,
                                  [col]: e.target.value,
                                }))
                              }
                              placeholder="0.0"
                              title={FEATURE_HINTS[col] ?? col}
                              className="fg-input h-11 px-3.5 font-mono text-[13.5px]"
                            />
                            {FEATURE_HINTS[col] && (
                              <p className="text-[11.5px] leading-4 text-muted-foreground">
                                {FEATURE_HINTS[col]}
                              </p>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>

              {formError && (
                <ErrorBanner title="Check Your Inputs" message={formError} />
              )}

              <div className="flex flex-wrap items-center gap-2.5 pt-1">
                <Button
                  type="submit"
                  disabled={!modelReady || featureColumns.length === 0 || predicting}
                  className="h-10 rounded-full px-5"
                >
                  {predicting && (
                    <Loader2
                      className="size-4 animate-spin"
                      aria-hidden="true"
                    />
                  )}
                  <span>
                    {predicting
                      ? "Checking Custom Payment..."
                      : "Check Custom Payment"}
                  </span>
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  onClick={handleReset}
                  disabled={predicting}
                  className="h-10 rounded-full px-4"
                >
                  <RotateCcw className="size-3.5" aria-hidden="true" />
                  <span>Clear Form</span>
                </Button>
              </div>
            </form>
          )}
        </CardContent>
      </Card>

      {/* Right Column: Sticky Risk Assessment Panel */}
      <div className="space-y-4 xl:sticky xl:top-24">
        {predictError && (
          <ErrorBanner title="Could Not Check Payment" message={predictError} />
        )}

        {result ? (
          <PredictionResultCard result={result} canExplain={resultFromDataset} />
        ) : (
          <Card className="border-border/90 bg-[var(--surface)] shadow-none">
            <CardContent className="flex flex-col items-center justify-center rounded-xl border border-dashed border-[var(--color-9)]/60 bg-[var(--accent-soft)]/20 mx-5 py-14 text-center">
              <div className="mb-3.5 flex size-12 items-center justify-center rounded-2xl border border-[var(--color-9)]/60 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                <ShieldCheck className="size-5" strokeWidth={1.8} aria-hidden="true" />
              </div>
              <h3 className="text-[17px] font-semibold text-foreground">
                Ready to Analyze
              </h3>
              <p className="mt-1.5 max-w-xs text-[13.5px] leading-relaxed text-muted-foreground">
                {inputMode === "lookup"
                  ? "Select a payment from the dataset and click Check Fraud Risk to view its risk score."
                  : "Fill in the payment groups or load an example, then click Check Custom Payment."}
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
