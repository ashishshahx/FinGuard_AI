"use client";

import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DatasetSelect,
  NoDatasetEmptyState,
} from "@/components/shared/DatasetSelectBar";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { WorkspaceSkeleton } from "@/components/shared/WorkspaceSkeleton";
import { EdaOverviewSection } from "@/components/eda/EdaOverviewSection";
import { EdaDistributionsSection } from "@/components/eda/EdaDistributionsSection";
import { EdaQualitySection } from "@/components/eda/EdaQualitySection";
import { EdaStatisticalSection } from "@/components/eda/EdaStatisticalSection";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { ApiError, apiClient } from "@/lib/api";
import { cn } from "@/lib/utils";
import type {
  EDADistributionsResponse,
  EDASummaryResponse,
} from "@/types/api";

type EdaTab = "overview" | "distributions" | "quality" | "statistics";

export function EdaWorkspace() {
  const searchParams = useSearchParams();
  const initialDataset = searchParams.get("dataset") ?? "";
  const { connectionState, datasets, selectedDataset, setSelectedDataset } =
    useBackendStatus();
  const availableDatasets = datasets.filter((d) => d.available);

  const [sampleRows, setSampleRows] = useState<number>(20000);
  const [previewRows, setPreviewRows] = useState<number>(10);
  const [activeTab, setActiveTab] = useState<EdaTab>("overview");

  const [summary, setSummary] = useState<EDASummaryResponse | null>(null);
  const [distributions, setDistributions] =
    useState<EDADistributionsResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (
      initialDataset &&
      availableDatasets.some((d) => d.name === initialDataset) &&
      selectedDataset !== initialDataset
    ) {
      setSelectedDataset(initialDataset);
    }
  }, [initialDataset, availableDatasets, selectedDataset, setSelectedDataset]);

  const loadEdaData = useCallback(async () => {
    if (!selectedDataset) return;
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const [summaryRes, distRes] = await Promise.all([
        apiClient.getEdaSummary({
          dataset: selectedDataset,
          sampleRows,
          previewRows,
        }),
        apiClient.getEdaDistributions({
          dataset: selectedDataset,
          sampleRows,
        }),
      ]);
      setSummary(summaryRes);
      setDistributions(distRes);
    } catch (err: unknown) {
      setSummary(null);
      setDistributions(null);
      setErrorMessage(
        err instanceof ApiError
          ? err.message
          : "Unable to load EDA analytics from the backend."
      );
    } finally {
      setIsLoading(false);
    }
  }, [selectedDataset, sampleRows, previewRows]);

  useEffect(() => {
    if (selectedDataset) {
      void loadEdaData();
    }
  }, [selectedDataset, loadEdaData]);

  if (connectionState === "checking" && datasets.length === 0) {
    return (
      <WorkspaceSkeleton
        message="Checking your uploaded data..."
        kpiCount={6}
      />
    );
  }

  if (connectionState === "disconnected" && datasets.length === 0) {
    return (
      <ErrorBanner
        title="Server is Offline"
        message="Please start the FinGuard AI server to explore your dataset insights."
      />
    );
  }

  if (availableDatasets.length === 0) {
    return <NoDatasetEmptyState />;
  }

  const tabs: { id: EdaTab; label: string }[] = [
    { id: "overview", label: "Summary & Preview" },
    { id: "distributions", label: "Fraud & Amounts" },
    { id: "quality", label: "Data Quality" },
    { id: "statistics", label: "Field Explorer" },
  ];

  return (
    <div className="space-y-5">
      {/* Compact Toolbar Strip */}
      <div className="grid gap-3 rounded-xl border border-border bg-card p-3.5 sm:grid-cols-2 lg:grid-cols-[1.2fr_1fr_1fr_auto] lg:items-end">
        <DatasetSelect
          datasets={datasets}
          value={selectedDataset}
          onChange={setSelectedDataset}
          disabled={isLoading}
        />

        <div className="space-y-1.5">
          <label
            htmlFor="eda-sample-rows"
            className="block text-[13px] font-medium text-muted-foreground"
          >
            Sample Slice Size
          </label>
          <select
            id="eda-sample-rows"
            value={sampleRows}
            onChange={(e) => setSampleRows(Number(e.target.value))}
            disabled={isLoading}
            className="fg-select"
          >
            {[1000, 5000, 10000, 20000, 50000, 100000].map((val) => (
              <option key={val} value={val}>
                {val.toLocaleString()} rows
              </option>
            ))}
          </select>
        </div>

        <div className="space-y-1.5">
          <label
            htmlFor="eda-preview-rows"
            className="block text-[13px] font-medium text-muted-foreground"
          >
            Preview Table Rows
          </label>
          <select
            id="eda-preview-rows"
            value={previewRows}
            onChange={(e) => setPreviewRows(Number(e.target.value))}
            disabled={isLoading}
            className="fg-select"
          >
            {[5, 10, 25, 50].map((val) => (
              <option key={val} value={val}>
                {val} rows
              </option>
            ))}
          </select>
        </div>

        <Button
          type="button"
          variant="outline"
          onClick={() => void loadEdaData()}
          disabled={isLoading || !selectedDataset}
        >
          <RefreshCw
            className={cn("size-3.5", isLoading && "animate-spin")}
            aria-hidden="true"
          />
          <span>Refresh</span>
        </Button>
      </div>

      {errorMessage && (
        <ErrorBanner
          message={errorMessage}
          onRetry={() => void loadEdaData()}
        />
      )}

      <SegmentedTabs
        items={tabs}
        value={activeTab}
        onChange={setActiveTab}
        ariaLabel="EDA sections"
      />

      {isLoading || !summary || !distributions ? (
        <WorkspaceSkeleton
          message={`Analyzing ${sampleRows.toLocaleString()} transactions...`}
          kpiCount={6}
        />
      ) : (
        <>
          {activeTab === "overview" && <EdaOverviewSection summary={summary} />}
          {activeTab === "distributions" && (
            <EdaDistributionsSection
              summary={summary}
              distributions={distributions}
            />
          )}
          {activeTab === "quality" && <EdaQualitySection summary={summary} />}
          {activeTab === "statistics" && (
            <EdaStatisticalSection
              dataset={selectedDataset}
              sampleRows={sampleRows}
              summary={summary}
            />
          )}
        </>
      )}
    </div>
  );
}
