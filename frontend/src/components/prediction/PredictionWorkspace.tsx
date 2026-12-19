"use client";

import { useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Database, Info, Layers, ShieldAlert } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import {
  DatasetSelect,
  NoDatasetEmptyState,
} from "@/components/shared/DatasetSelectBar";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { WorkspaceSkeleton } from "@/components/shared/WorkspaceSkeleton";
import { SinglePredictionPanel } from "@/components/prediction/SinglePredictionPanel";
import { BatchPredictionPanel } from "@/components/prediction/BatchPredictionPanel";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { apiClient } from "@/lib/api";
import type { TransactionDatasetInfo } from "@/types/api";

type PredictionTab = "single" | "batch";

export function PredictionWorkspace() {
  const searchParams = useSearchParams();
  const initialDataset = searchParams.get("dataset") ?? "";
  const initialTx = searchParams.get("tx") ?? "";
  const modeParam = searchParams.get("mode") ?? "";

  const {
    connectionState,
    health,
    datasets,
    selectedDataset,
    setSelectedDataset,
  } = useBackendStatus();
  const availableDatasets = datasets.filter((d) => d.available);
  const modelReady = Boolean(health?.model_available && health?.model_loaded);

  const [activeTab, setActiveTab] = useState<PredictionTab>(
    modeParam === "upload" ? "batch" : "single"
  );
  const [datasetInfo, setDatasetInfo] = useState<TransactionDatasetInfo | null>(
    null
  );
  const [datasetInfoLoading, setDatasetInfoLoading] = useState(false);
  const [datasetInfoError, setDatasetInfoError] = useState(false);

  useEffect(() => {
    if (modeParam === "upload") {
      setActiveTab("batch");
    } else if (modeParam === "manual" || modeParam === "saved") {
      setActiveTab("single");
    }
  }, [modeParam]);

  useEffect(() => {
    if (
      initialDataset &&
      availableDatasets.some((d) => d.name === initialDataset) &&
      selectedDataset !== initialDataset
    ) {
      setSelectedDataset(initialDataset);
    }
  }, [initialDataset, availableDatasets, selectedDataset, setSelectedDataset]);

  useEffect(() => {
    if (!selectedDataset) return;
    let active = true;
    setDatasetInfoLoading(true);
    setDatasetInfoError(false);
    apiClient
      .listTransactions({ dataset: selectedDataset, page: 1, pageSize: 1 })
      .then((res) => {
        if (active) {
          setDatasetInfo(res.dataset_info);
          setDatasetInfoLoading(false);
        }
      })
      .catch(() => {
        if (active) {
          setDatasetInfo(null);
          setDatasetInfoError(true);
          setDatasetInfoLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [selectedDataset]);

  if (connectionState === "checking" && datasets.length === 0) {
    return (
      <WorkspaceSkeleton
        message="Preparing fraud check tools..."
        kpiCount={3}
      />
    );
  }

  if (connectionState === "disconnected" && datasets.length === 0) {
    return (
      <ErrorBanner
        title="Server is Offline"
        message="Please start the FinGuard AI server to check transactions for fraud."
      />
    );
  }

  if (availableDatasets.length === 0) {
    return <NoDatasetEmptyState />;
  }

  return (
    <div className="space-y-5">
      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardContent className="grid items-stretch gap-4 md:grid-cols-3">
          <div className="flex h-full flex-col justify-between rounded-xl border border-border bg-[var(--surface-2)]/35 p-3.5">
            <div className="mb-2.5 flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="flex size-7 shrink-0 items-center justify-center rounded-md border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                  <Database className="size-3.5" aria-hidden="true" />
                </span>
                <span className="text-[13px] font-semibold tracking-wide text-foreground">
                  Reference Dataset
                </span>
              </div>
              <Badge
                variant="outline"
                className={
                  datasetInfoError
                    ? "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[11px] text-[var(--status-fraud)]"
                    : datasetInfoLoading
                    ? "border-[var(--color-9)] bg-[var(--accent-soft)] text-[11px] text-[var(--accent-deep)]"
                    : "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[11px] text-[var(--status-non-fraud)]"
                }
              >
                {datasetInfoLoading
                  ? "Loading..."
                  : datasetInfoError
                  ? "Unavailable"
                  : datasetInfo
                  ? "Loaded"
                  : "Ready"}
              </Badge>
            </div>
            <DatasetSelect
              datasets={datasets}
              value={selectedDataset}
              onChange={setSelectedDataset}
              label="Selected File"
            />
          </div>

          <KpiCard
            label="Payments in File"
            value={
              datasetInfoLoading
                ? "Loading..."
                : datasetInfo
                ? datasetInfo.total_transactions.toLocaleString()
                : "Unavailable"
            }
            subtext="Records available to reference"
            tone="sky"
            icon={Layers}
            className="flex h-full flex-col justify-between shadow-none"
          />

          <KpiCard
            label="Recorded Fraud Cases"
            value={
              datasetInfoLoading
                ? "Loading..."
                : datasetInfo?.known_fraud_records !== null &&
                  datasetInfo?.known_fraud_records !== undefined
                ? datasetInfo.known_fraud_records
                : "N/A"
            }
            subtext="Confirmed past cases in file"
            tone="fraud"
            icon={ShieldAlert}
            className="flex h-full flex-col justify-between shadow-none"
          />
        </CardContent>
      </Card>

      {!modelReady && (
        <ErrorBanner
          title="Fraud Check Model Not Ready"
          message={
            health?.model_error ??
            "The fraud detection model could not be loaded on the server."
          }
        />
      )}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <SegmentedTabs
          items={[
            { id: "single", label: "Check One Payment" },
            { id: "batch", label: "Check Many (CSV)" },
          ]}
          value={activeTab}
          onChange={setActiveTab}
          ariaLabel="Fraud check modes"
        />

        <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
          <Info className="size-3.5 shrink-0" aria-hidden="true" />
          <span>
            Checks run instantly and do not change your saved files.
          </span>
        </div>
      </div>

      {activeTab === "single" ? (
        <SinglePredictionPanel
          dataset={selectedDataset}
          modelReady={modelReady}
          modelMetadata={health?.model_metadata ?? null}
          initialTxId={initialTx}
          initialInputMode={modeParam === "manual" ? "custom" : "lookup"}
        />
      ) : (
        <BatchPredictionPanel
          dataset={selectedDataset}
          modelReady={modelReady}
          initialSourceMode={modeParam === "upload" ? "upload" : "dataset"}
        />
      )}
    </div>
  );
}
