"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Building2,
  Check,
  CheckCircle2,
  ClipboardCheck,
  Cpu,
  Database,
  FileCheck,
  FileUp,
  GraduationCap,
  HelpCircle,
  Network,
  RefreshCw,
  ScanSearch,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Upload,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { CheckFraudModal } from "@/components/shared/CheckFraudModal";
import {
  DatasetSelect,
  NoDatasetEmptyState,
} from "@/components/shared/DatasetSelectBar";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { StatusIndicator } from "@/components/shared/StatusIndicator";
import { WorkspaceSkeleton } from "@/components/shared/WorkspaceSkeleton";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { ApiError, apiClient } from "@/lib/api";
import { formatCellValue } from "@/lib/chart-theme";
import { DEFAULT_FRAUD_THRESHOLD } from "@/lib/constants";
import { cn } from "@/lib/utils";
import type { EDASummaryResponse, TransactionListResponse } from "@/types/api";

const TOOLS = [
  {
    href: "/prediction?mode=manual",
    title: "Check a Payment",
    description:
      "Enter payment details to check whether a transaction looks safe or potentially suspicious. Get a clear result in seconds.",
    icon: ShieldCheck,
  },
  {
    href: "/upload",
    title: "Upload Transaction Data",
    description:
      "Upload a CSV file to review multiple transactions together. Identify unusual payments and get an overview of your data.",
    icon: Upload,
  },
  {
    href: "/eda",
    title: "Payment Insights",
    description:
      "Inspect payment amounts, fraud vs. safe ratios, missing values, and column correlations across your saved dataset.",
    icon: BarChart3,
  },
  {
    href: "/explainability",
    title: "Understand Risk Alerts",
    description:
      "Find out why a payment was flagged. Read simple explanations of the details and activity that contributed to the risk alert.",
    icon: HelpCircle,
  },
  {
    href: "/graph",
    title: "Explore Payment Connections",
    description:
      "Discover connections between payments through shared cards and billing addresses. Understand how different transactions may be related.",
    icon: Network,
  },
] as const;

const WORKFLOW_STEPS = [
  {
    id: "input",
    number: "01",
    title: "Add Your Transaction Data",
    description:
      "Enter the details of a single payment or upload a CSV file containing multiple transactions.",
    icon: FileUp,
  },
  {
    id: "review",
    number: "02",
    title: "Your Data Gets Reviewed",
    description:
      "FinGuard AI checks the submitted information and prepares your transactions for analysis. For CSV uploads, you can also review an overview of your data.",
    icon: ClipboardCheck,
  },
  {
    id: "detect",
    number: "03",
    title: "Detect Unusual Activity",
    description:
      "The system examines transaction details and connections between payments to identify patterns that may indicate suspicious activity.",
    icon: ScanSearch,
  },
  {
    id: "results",
    number: "04",
    title: "Understand Your Results",
    description:
      "View the risk result for each transaction and understand why a payment was flagged through clear, easy-to-understand explanations.",
    icon: FileCheck,
  },
] as const;

const INTENDED_AUDIENCES = [
  {
    title: "Students & Learners",
    description: "To understand AI-based fraud detection.",
    icon: GraduationCap,
  },
  {
    title: "Small Businesses",
    description: "To review transaction records and identify unusual activity.",
    icon: Building2,
  },
  {
    title: "Finance & Risk Enthusiasts",
    description: "To explore suspicious payment patterns and risk analysis.",
    icon: TrendingUp,
  },
] as const;

export function HomeLanding() {
  const [checkModalOpen, setCheckModalOpen] = useState(false);
  const {
    connectionState,
    health,
    datasets,
    selectedDataset,
    setSelectedDataset,
    errorMessage: backendError,
    refresh,
  } = useBackendStatus();
  const availableDatasets = datasets.filter((d) => d.available);
  const modelReady = Boolean(health?.model_available && health?.model_loaded);

  const [summary, setSummary] = useState<EDASummaryResponse | null>(null);
  const [txList, setTxList] = useState<TransactionListResponse | null>(null);
  const [statsLoading, setStatsLoading] = useState(false);
  const [statsError, setStatsError] = useState<string | null>(null);

  const loadLiveStats = useCallback(async () => {
    if (!selectedDataset) {
      setSummary(null);
      setTxList(null);
      return;
    }
    setStatsLoading(true);
    setStatsError(null);
    try {
      const [summaryRes, txRes] = await Promise.all([
        apiClient.getEdaSummary({
          dataset: selectedDataset,
          sampleRows: 20000,
          previewRows: 5,
        }),
        apiClient.listTransactions({
          dataset: selectedDataset,
          page: 1,
          pageSize: 5,
        }),
      ]);
      setSummary(summaryRes);
      setTxList(txRes);
    } catch (err: unknown) {
      setStatsError(
        err instanceof ApiError
          ? err.message
          : "Unable to load live dataset statistics from the backend."
      );
    } finally {
      setStatsLoading(false);
    }
  }, [selectedDataset]);

  useEffect(() => {
    if (selectedDataset) {
      void loadLiveStats();
    }
  }, [selectedDataset, loadLiveStats]);

  const fraudSummary = summary?.fraud_analysis;
  const fraudPct = fraudSummary?.fraud_percentage ?? null;

  return (
    <div className="space-y-20 pb-12">
      {/* 1. Hero Section */}
      <section
        id="hero"
        className="relative overflow-hidden rounded-[28px] border border-border bg-[var(--surface)]/95 px-6 py-8 shadow-[0_12px_36px_-26px_rgba(60,52,137,0.18)] backdrop-blur-md sm:px-10 sm:py-10 lg:px-12 lg:py-11"
      >
        <div
          aria-hidden="true"
          className="fg-drift-slow pointer-events-none absolute -top-28 -right-24 size-96 rounded-full bg-[var(--accent-soft)]/70 blur-3xl"
        />

        <div className="relative grid items-center gap-8 lg:grid-cols-[1.02fr_1.08fr] lg:gap-10">
          {/* Left: Hero Copy & CTA */}
          <div className="space-y-5">
            <Badge
              variant="secondary"
              className="fg-hero-pill inline-flex h-[37px] items-center gap-2.5 rounded-full border border-[var(--color-9)] bg-gradient-to-r from-[var(--accent-soft)] via-[#F5F3FF] to-[var(--accent-soft)] px-5 py-0 text-[14px] font-semibold tracking-tight text-[var(--accent-deep)] shadow-none"
            >
              <Sparkles
                className="size-4 shrink-0 text-[var(--accent-strong)]"
                strokeWidth={2}
                aria-hidden="true"
              />
              <span>AI-Based Fraud Detection System</span>
            </Badge>

            <h1 className="text-[34px] leading-[1.08] font-bold tracking-[-0.03em] text-foreground sm:text-[44px] lg:text-[46px] xl:text-[50px]">
              <span className="block text-[var(--accent-strong)]">
                Know the Risk
              </span>
              <span className="block text-foreground lg:whitespace-nowrap">
                Behind Every Payment
              </span>
            </h1>

            <p className="fg-description max-w-xl text-left">
              Check a single payment in seconds or upload a CSV file to review
              multiple transactions. Get clear Safe or High Risk results with
              simple explanations that help you understand suspicious activity.
            </p>

            <div className="flex flex-wrap items-center gap-3.5 pt-0.5">
              <Button
                type="button"
                size="lg"
                onClick={() => setCheckModalOpen(true)}
                className="group h-11 rounded-full px-6 text-[15px] font-semibold transition-all duration-200 hover:-translate-y-0.5 hover:shadow-[0_10px_22px_-8px_rgba(91,83,200,0.42)]"
              >
                <span>Check a Payment</span>
                <ArrowRight
                  className="size-4 transition-transform duration-200 group-hover:translate-x-0.5"
                  aria-hidden="true"
                />
              </Button>

              <a
                href="#tools"
                className="inline-flex h-11 items-center justify-center rounded-full border border-input bg-background px-6 text-[15px] font-semibold transition-colors duration-200 hover:border-[var(--accent-strong)]/60 hover:bg-[var(--accent-soft)]/50 hover:text-[var(--accent-deep)]"
              >
                Explore Tools
              </a>
            </div>

            <div className="flex flex-wrap items-center gap-x-6 gap-y-2 pt-1 text-[13.5px] font-medium text-muted-foreground lg:flex-nowrap">
              <span className="inline-flex items-center gap-2 whitespace-nowrap">
                <CheckCircle2
                  className="size-4 shrink-0 text-[var(--accent-strong)]"
                  strokeWidth={2}
                  aria-hidden="true"
                />
                Manual or CSV Check
              </span>
              <span className="inline-flex items-center gap-2 whitespace-nowrap">
                <CheckCircle2
                  className="size-4 shrink-0 text-[var(--accent-strong)]"
                  strokeWidth={2}
                  aria-hidden="true"
                />
                Clear Risk Results
              </span>
              <span className="inline-flex items-center gap-2 whitespace-nowrap">
                <CheckCircle2
                  className="size-4 shrink-0 text-[var(--accent-strong)]"
                  strokeWidth={2}
                  aria-hidden="true"
                />
                Easy-to-Read Reports
              </span>
            </div>
          </div>

          {/* Right: Transparent Fintech Payment Security & Fraud Detection Illustration */}
          <div className="relative flex items-center justify-center lg:justify-end">
            <svg
              viewBox="0 0 460 284"
              className="h-auto w-full max-w-[520px] bg-transparent"
              fill="none"
              role="img"
              aria-label="Illustration showing payment cards screened through a security shield to identify safe and suspicious transactions"
            >
              <defs>
                <linearGradient
                  id="fgHeroCardGrad"
                  x1="18"
                  y1="54"
                  x2="174"
                  y2="158"
                  gradientUnits="userSpaceOnUse"
                >
                  <stop offset="0%" stopColor="#6E66D8" />
                  <stop offset="100%" stopColor="#3C3489" />
                </linearGradient>
                <linearGradient
                  id="fgHeroShieldGrad"
                  x1="238"
                  y1="90"
                  x2="238"
                  y2="188"
                  gradientUnits="userSpaceOnUse"
                >
                  <stop offset="0%" stopColor="#FFFFFF" />
                  <stop offset="100%" stopColor="#ECEBFB" />
                </linearGradient>
                <filter
                  id="fgHeroFloat"
                  x="-12%"
                  y="-12%"
                  width="124%"
                  height="130%"
                >
                  <feDropShadow
                    dx="0"
                    dy="8"
                    stdDeviation="6"
                    floodColor="#3C3489"
                    floodOpacity="0.1"
                  />
                </filter>
              </defs>

              {/* Flow Paths: Payment Card -> Shield -> Outcomes */}
              <path
                d="M172 108 C198 108, 198 138, 214 138"
                stroke="#7F77DD"
                strokeWidth="2.2"
                strokeDasharray="6 6"
                strokeLinecap="round"
                className="fg-hero-flow-line"
              />
              <path
                d="M276 126 C298 126, 294 68, 318 68"
                stroke="#10B981"
                strokeWidth="2.2"
                strokeDasharray="6 6"
                strokeLinecap="round"
                className="fg-hero-flow-line"
              />
              <path
                d="M276 152 C298 152, 294 212, 318 212"
                stroke="#E11D48"
                strokeWidth="2.2"
                strokeDasharray="6 6"
                strokeLinecap="round"
                className="fg-hero-flow-line"
              />
              <path
                d="M120 228 C196 254, 272 248, 318 222"
                stroke="#F43F5E"
                strokeWidth="1.6"
                strokeDasharray="4 4"
                opacity="0.72"
                className="fg-hero-flow-line"
              />

              {/* Payment Card Stack (Subtle Floating Movement) */}
              <g className="fg-hero-float-card">
                {/* Secondary background payment card */}
                <rect
                  x="34"
                  y="34"
                  width="144"
                  height="94"
                  rx="16"
                  fill="#ECEBFB"
                  stroke="#B9B3F3"
                  strokeWidth="1.5"
                  filter="url(#fgHeroFloat)"
                />

                {/* Primary stylized payment card */}
                <g filter="url(#fgHeroFloat)">
                  <rect
                    x="18"
                    y="54"
                    width="154"
                    height="102"
                    rx="16"
                    fill="url(#fgHeroCardGrad)"
                  />
                  <rect
                    x="36"
                    y="74"
                    width="24"
                    height="18"
                    rx="4"
                    fill="#C9C4FF"
                    opacity="0.92"
                  />
                  <path
                    d="M44 74v18M52 74v18M36 83h24"
                    stroke="#3C3489"
                    strokeWidth="1"
                    opacity="0.45"
                  />
                  <path
                    d="M144 76a9 9 0 0 1 0 12M150 73a13 13 0 0 1 0 18"
                    stroke="#C9C4FF"
                    strokeWidth="1.6"
                    strokeLinecap="round"
                    opacity="0.82"
                  />
                  <rect
                    x="36"
                    y="112"
                    width="74"
                    height="7"
                    rx="3.5"
                    fill="#FFFFFF"
                    opacity="0.9"
                  />
                  <rect
                    x="36"
                    y="127"
                    width="44"
                    height="6"
                    rx="3"
                    fill="#C9C4FF"
                    opacity="0.72"
                  />
                  <circle cx="144" cy="128" r="8" fill="#FFFFFF" opacity="0.22" />
                  <circle cx="153" cy="128" r="8" fill="#C9C4FF" opacity="0.36" />
                </g>

                {/* Bottom-left connected payment node */}
                <g filter="url(#fgHeroFloat)">
                  <rect
                    x="42"
                    y="194"
                    width="112"
                    height="50"
                    rx="14"
                    fill="#FFFFFF"
                    stroke="#E9E6F5"
                    strokeWidth="1.5"
                  />
                  <circle cx="66" cy="219" r="11" fill="#FCE7F3" />
                  <circle cx="66" cy="219" r="4.5" fill="#E11D48" />
                  <rect
                    x="86"
                    y="211"
                    width="52"
                    height="6"
                    rx="3"
                    fill="#3C3489"
                    opacity="0.78"
                  />
                  <rect
                    x="86"
                    y="223"
                    width="36"
                    height="5"
                    rx="2.5"
                    fill="#A3A1B3"
                    opacity="0.62"
                  />
                </g>
              </g>

              {/* Central FinGuard Security Shield */}
              <circle
                cx="238"
                cy="138"
                r="54"
                stroke="#B9B3F3"
                strokeWidth="1.4"
                strokeDasharray="4 4"
                className="fg-hero-ring-spin"
              />
              <circle cx="238" cy="138" r="42" fill="#ECEBFB" opacity="0.85" />
              <g filter="url(#fgHeroFloat)" className="fg-hero-float-shield">
                <path
                  d="M238 91L206 104.5v25c0 22.8 13.6 43.4 32 49.5 18.4-6.1 32-26.7 32-49.5v-25L238 91z"
                  fill="url(#fgHeroShieldGrad)"
                  stroke="#5B53C8"
                  strokeWidth="2.4"
                  strokeLinejoin="round"
                />
                <circle cx="238" cy="133" r="16" fill="#5B53C8" />
                <path
                  d="M231.5 133.5l4.2 4.2 8.8-9.2"
                  stroke="#FFFFFF"
                  strokeWidth="2.4"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </g>

              {/* Outcome Indicators (Subtle Staggered Float) */}
              <g className="fg-hero-float-outcome">
                {/* Top-right Verified / Safe Payment Indicator */}
                <g filter="url(#fgHeroFloat)">
                  <rect
                    x="318"
                    y="36"
                    width="124"
                    height="64"
                    rx="16"
                    fill="#FFFFFF"
                    stroke="#A6E3CD"
                    strokeWidth="1.8"
                  />
                  <circle cx="344" cy="68" r="13" fill="#ECFDF5" />
                  <path
                    d="M338.5 68.5l3.6 3.6 7.4-7.6"
                    stroke="#10B981"
                    strokeWidth="2.2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                  <rect
                    x="366"
                    y="56"
                    width="56"
                    height="7"
                    rx="3.5"
                    fill="#0F0E16"
                    opacity="0.82"
                  />
                  <rect
                    x="366"
                    y="70"
                    width="38"
                    height="6"
                    rx="3"
                    fill="#10B981"
                    opacity="0.62"
                  />
                </g>

                {/* Bottom-right Suspicious / Flagged Alert Indicator */}
                <g filter="url(#fgHeroFloat)">
                  <rect
                    x="318"
                    y="176"
                    width="124"
                    height="68"
                    rx="16"
                    fill="#FFFFFF"
                    stroke="#F3C1D3"
                    strokeWidth="1.8"
                  />
                  <circle cx="344" cy="210" r="13" fill="#FFF1F2" />
                  <path
                    d="M344 203.5v7.5"
                    stroke="#E11D48"
                    strokeWidth="2.2"
                    strokeLinecap="round"
                  />
                  <circle cx="344" cy="215.5" r="1.4" fill="#E11D48" />
                  <rect
                    x="366"
                    y="198"
                    width="56"
                    height="7"
                    rx="3.5"
                    fill="#0F0E16"
                    opacity="0.82"
                  />
                  <rect
                    x="366"
                    y="212"
                    width="44"
                    height="6"
                    rx="3"
                    fill="#E11D48"
                    opacity="0.66"
                  />
                  <rect
                    x="366"
                    y="224"
                    width="28"
                    height="5"
                    rx="2.5"
                    fill="#A3A1B3"
                    opacity="0.52"
                  />
                </g>
              </g>
            </svg>
          </div>
        </div>
      </section>

      {/* 2. Live Workspace Telemetry */}
      <section
        id="live-overview"
        aria-labelledby="live-overview-heading"
        className="space-y-5 rounded-[24px] border border-border bg-[var(--surface)]/95 p-6 shadow-[0_10px_32px_-24px_rgba(60,52,137,0.16)] sm:p-8"
      >
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-border/70 pb-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2.5">
              <h2 id="live-overview-heading" className="fg-heading text-[22px] sm:text-[24px]">
                Live Workspace Overview
              </h2>
              <StatusIndicator
                state={connectionState}
                label={
                  connectionState === "connected"
                    ? "Backend Connected"
                    : connectionState === "checking"
                    ? "Connecting..."
                    : "Backend Offline"
                }
              />
            </div>
            <p className="text-[14px] text-muted-foreground">
              Real-time transaction metrics, recorded fraud rates, and GAT model readiness from the active dataset.
            </p>
          </div>

          <div className="flex flex-wrap items-end gap-3">
            {availableDatasets.length > 0 && (
              <div className="w-56">
                <DatasetSelect
                  datasets={datasets}
                  value={selectedDataset}
                  onChange={setSelectedDataset}
                  disabled={statsLoading}
                  label="Active Dataset"
                  id="home-dataset-select"
                />
              </div>
            )}
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => {
                void refresh();
                if (selectedDataset) void loadLiveStats();
              }}
              disabled={connectionState === "checking" || statsLoading}
              className="h-10 rounded-full px-4"
            >
              <RefreshCw
                className={cn(
                  "size-3.5",
                  (connectionState === "checking" || statsLoading) && "animate-spin"
                )}
                aria-hidden="true"
              />
              <span>Refresh</span>
            </Button>
          </div>
        </div>

        {connectionState === "checking" && datasets.length === 0 ? (
          <WorkspaceSkeleton
            message="Connecting to FinGuard AI backend and loading live statistics..."
            kpiCount={4}
          />
        ) : connectionState === "disconnected" && datasets.length === 0 ? (
          <ErrorBanner
            title="FinGuard AI Backend Offline"
            message={
              backendError ??
              "Start the FastAPI backend server to load live dataset statistics and fraud detection tools."
            }
            onRetry={() => void refresh()}
          />
        ) : availableDatasets.length === 0 ? (
          <NoDatasetEmptyState />
        ) : (
          <div className="space-y-5">
            {statsError && (
              <ErrorBanner
                message={statsError}
                onRetry={() => void loadLiveStats()}
              />
            )}

            <div className="grid grid-cols-2 gap-3.5 lg:grid-cols-4">
              <KpiCard
                label="Sampled Transactions"
                value={summary ? summary.total_rows : statsLoading ? "Loading..." : "—"}
                subtext={
                  summary
                    ? `${summary.total_columns} columns · ${summary.missing_values.toLocaleString()} missing cells`
                    : "Computed from active dataset"
                }
                tone="sky"
                icon={Database}
              />
              <KpiCard
                label="Recorded Fraud Rate"
                value={
                  fraudPct !== null
                    ? `${fraudPct.toFixed(2)}%`
                    : statsLoading
                    ? "Loading..."
                    : "N/A"
                }
                subtext={
                  fraudSummary?.available &&
                  fraudSummary.fraud_count !== null &&
                  fraudSummary.fraud_count !== undefined
                    ? `${fraudSummary.fraud_count.toLocaleString()} fraud / ${(
                        fraudSummary.non_fraud_count ?? 0
                      ).toLocaleString()} safe`
                    : "No isFraud column in dataset"
                }
                tone="fraud"
                icon={ShieldAlert}
              />
              <KpiCard
                label="Loaded Slice Records"
                value={
                  txList?.dataset_info
                    ? txList.dataset_info.total_transactions
                    : statsLoading
                    ? "Loading..."
                    : "—"
                }
                subtext={
                  txList?.dataset_info?.known_fraud_records !== null &&
                  txList?.dataset_info?.known_fraud_records !== undefined
                    ? `${txList.dataset_info.known_fraud_records.toLocaleString()} confirmed fraud in slice`
                    : "Transactions available to inspect"
                }
                tone="mint"
                icon={ShieldCheck}
              />
              <KpiCard
                label="GAT Detection Engine"
                value={modelReady ? "Active" : "Unavailable"}
                subtext={
                  modelReady && health?.model_metadata
                    ? `${health.model_metadata.input_dim}D · ${health.model_metadata.heads} heads · ${(
                        DEFAULT_FRAUD_THRESHOLD * 100
                      ).toFixed(0)}% cutoff`
                    : health?.model_error || "Model checkpoint offline"
                }
                tone={modelReady ? "mint" : "warning"}
                icon={Cpu}
              />
            </div>

            {txList && txList.items.length > 0 && (
              <div className="space-y-2.5">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="text-[13px] font-semibold text-foreground">
                    Sample Transactions from{" "}
                    <span className="font-mono text-[var(--accent-deep)]">
                      {selectedDataset}
                    </span>
                  </p>
                  <Link
                    href={`/eda?dataset=${encodeURIComponent(selectedDataset)}`}
                    className="inline-flex items-center gap-1 text-[13px] font-semibold text-[var(--accent-strong)] hover:underline"
                  >
                    <span>Explore Full Insights</span>
                    <ArrowRight className="size-3.5" aria-hidden="true" />
                  </Link>
                </div>

                <div className="overflow-x-auto rounded-xl border border-border">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Transaction ID</TableHead>
                        <TableHead className="text-right">Amount</TableHead>
                        <TableHead className="text-right">Card ID</TableHead>
                        <TableHead className="text-right">Billing Area</TableHead>
                        <TableHead>Recorded Label</TableHead>
                        <TableHead className="text-right">Actions</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {txList.items.map((row, idx) => {
                        const txId = String(row.TransactionID ?? idx);
                        const hasLabel = row.isFraud === 0 || row.isFraud === 1;
                        const isFraud = row.isFraud === 1;
                        return (
                          <TableRow key={txId}>
                            <TableCell className="font-mono font-semibold text-foreground">
                              {txId}
                            </TableCell>
                            <TableCell className="text-right font-mono">
                              {row.TransactionAmt !== undefined &&
                              row.TransactionAmt !== null
                                ? `$${formatCellValue(row.TransactionAmt)}`
                                : "—"}
                            </TableCell>
                            <TableCell className="text-right font-mono text-muted-foreground">
                              {formatCellValue(row.card1)}
                            </TableCell>
                            <TableCell className="text-right font-mono text-muted-foreground">
                              {formatCellValue(row.addr1)}
                            </TableCell>
                            <TableCell>
                              {hasLabel ? (
                                <Badge
                                  variant="outline"
                                  className={
                                    isFraud
                                      ? "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] text-[var(--status-fraud)]"
                                      : "border-[var(--status-non-fraud-border)] bg-[var(--status-non-fraud-muted)] text-[var(--status-non-fraud)]"
                                  }
                                >
                                  {isFraud ? "Fraud" : "Safe"}
                                </Badge>
                              ) : (
                                <span className="text-muted-foreground">—</span>
                              )}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="inline-flex items-center gap-3">
                                <Link
                                  href={`/prediction?dataset=${encodeURIComponent(
                                    selectedDataset
                                  )}&tx=${encodeURIComponent(txId)}`}
                                  className="font-semibold text-primary hover:underline"
                                >
                                  Check Risk
                                </Link>
                                <Link
                                  href={`/explainability?dataset=${encodeURIComponent(
                                    selectedDataset
                                  )}&tx=${encodeURIComponent(txId)}`}
                                  className="font-medium text-muted-foreground hover:text-foreground hover:underline"
                                >
                                  Why Flagged
                                </Link>
                              </div>
                            </TableCell>
                          </TableRow>
                        );
                      })}
                    </TableBody>
                  </Table>
                </div>
              </div>
            )}
          </div>
        )}
      </section>

      {/* 3. Explore Tools Section */}
      <section id="tools" className="scroll-mt-24 space-y-7">
        <div className="text-left">
          <h2 className="fg-heading">
            Everything you need to check suspicious payments
          </h2>
        </div>

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          {TOOLS.map((tool) => {
            const Icon = tool.icon;
            return (
              <Link
                key={tool.href}
                href={tool.href}
                className="group flex h-full flex-col justify-between rounded-[20px] border border-border bg-[var(--surface)] p-6 shadow-[0_6px_24px_-16px_rgba(60,52,137,0.14)] transition-all duration-200 hover:-translate-y-1 hover:border-[var(--accent-strong)]/70 hover:shadow-[0_18px_36px_-18px_rgba(91,83,200,0.26)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              >
                <div>
                  <div className="flex items-start justify-between gap-3">
                    <span className="inline-flex size-11 shrink-0 items-center justify-center rounded-[13px] border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)] transition-colors duration-200 group-hover:border-[var(--accent-strong)] group-hover:bg-[var(--accent-strong)] group-hover:text-[var(--surface)]">
                      <Icon
                        className="size-5"
                        strokeWidth={1.75}
                        aria-hidden="true"
                      />
                    </span>
                    <ArrowUpRight
                      className="mt-0.5 size-4 shrink-0 text-muted-foreground/70 transition-all duration-200 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:text-[var(--accent-strong)]"
                      strokeWidth={1.75}
                      aria-hidden="true"
                    />
                  </div>
                  <h3 className="mt-5 text-[17px] leading-snug font-semibold text-foreground transition-colors duration-200 group-hover:text-[var(--accent-deep)]">
                    {tool.title}
                  </h3>
                  <p className="mt-2.5 text-left text-[14px] leading-[22px] font-normal text-muted-foreground">
                    {tool.description}
                  </p>
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      {/* 3. How It Works Section — Vertical Zig-Zag Timeline */}
      <section id="workflow" className="scroll-mt-24 space-y-12">
        <div className="mx-auto max-w-2xl space-y-3 text-center">
          <h2 className="fg-heading">
            How FinGuard AI Works
          </h2>
          <p className="fg-description">
            Checking suspicious payments doesn&apos;t have to be complicated.
            Follow four simple steps to check transactions, identify unusual
            activity and understand the results.
          </p>
        </div>

        <div className="relative mx-auto max-w-6xl">
          {/* Central vertical connecting line on desktop, left-aligned on mobile */}
          <div
            aria-hidden="true"
            className="absolute top-10 bottom-10 left-5 w-px bg-gradient-to-b from-[var(--color-14)] via-[var(--color-9)] to-[var(--color-14)] md:left-1/2 md:-translate-x-1/2"
          />

          <div className="space-y-8 md:space-y-12">
            {WORKFLOW_STEPS.map((step, idx) => {
              const Icon = step.icon;
              const isLeft = idx % 2 === 0;

              return (
                <div
                  key={step.id}
                  className="relative grid grid-cols-1 items-center gap-4 pl-14 md:grid-cols-2 md:gap-16 md:pl-0"
                >
                  {/* Prominent numbered indicator on the timeline */}
                  <div
                    aria-hidden="true"
                    className="absolute top-7 left-0 z-10 flex size-10 items-center justify-center rounded-full border border-[var(--color-9)] bg-[var(--surface)] text-[13px] font-semibold text-[var(--accent-deep)] shadow-[0_6px_16px_-8px_rgba(91,83,200,0.4)] ring-4 ring-[var(--bg)] tabular-nums md:top-1/2 md:left-1/2 md:size-11 md:-translate-x-1/2 md:-translate-y-1/2"
                  >
                    {step.number}
                  </div>

                  {/* Subtle horizontal connector tick on desktop */}
                  <div
                    aria-hidden="true"
                    className={cn(
                      "hidden md:block md:absolute md:top-1/2 md:h-px md:w-8 md:-translate-y-1/2 md:bg-[var(--color-9)]/65",
                      isLeft
                        ? "md:right-1/2 md:mr-[22px]"
                        : "md:left-1/2 md:ml-[22px]"
                    )}
                  />

                  {/* Alternating Left / Right Step Block */}
                  <div
                    className={cn(
                      "rounded-[22px] border border-border bg-[var(--surface)]/95 p-6 shadow-[0_12px_32px_-24px_rgba(60,52,137,0.18)] transition-colors duration-200 hover:border-[var(--color-9)] sm:p-7",
                      isLeft ? "md:col-start-1" : "md:col-start-2"
                    )}
                  >
                    {/* Header row: Refined Icon + Step Tag + Large Step Number */}
                    <div className="flex items-center justify-between gap-4">
                      <div className="flex items-center gap-3">
                        <span className="inline-flex size-10 shrink-0 items-center justify-center rounded-[12px] border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                          <Icon
                            className="size-[18px]"
                            strokeWidth={1.75}
                            aria-hidden="true"
                          />
                        </span>
                        <span className="text-[11px] font-semibold tracking-[0.12em] text-[var(--accent-strong)] uppercase">
                          STEP {step.number}
                        </span>
                      </div>
                      <span
                        aria-hidden="true"
                        className="text-[30px] leading-none font-semibold tracking-tight text-[var(--color-9)]/80 tabular-nums select-none"
                      >
                        {step.number}
                      </span>
                    </div>

                    {/* Step Content + Lightweight Visual Illustration */}
                    <div className="mt-4 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between lg:gap-5">
                      <div className="min-w-0 flex-1 space-y-1.5 text-left">
                        <h3 className="text-[17px] leading-snug font-semibold text-foreground sm:text-[18px]">
                          {step.title}
                        </h3>
                        <p className="text-[14px] leading-[22px] font-normal text-muted-foreground">
                          {step.description}
                        </p>
                      </div>

                      {/* Secondary Lightweight Visual */}
                      <div
                        aria-hidden="true"
                        className="w-full shrink-0 rounded-[14px] bg-[var(--accent-soft)]/45 p-3 lg:w-[192px]"
                      >
                        {step.id === "input" && (
                          <div className="space-y-2 text-[11px]">
                            <div className="flex items-center justify-between rounded-[9px] bg-[var(--surface)] px-2.5 py-1.5 text-muted-foreground">
                              <span>Single Payment</span>
                              <span className="font-semibold text-foreground">
                                Form
                              </span>
                            </div>
                            <div className="flex items-center justify-between rounded-[9px] border border-dashed border-[var(--color-9)] bg-[var(--surface)]/75 px-2.5 py-1.5 font-medium text-[var(--accent-deep)]">
                              <span>transactions.csv</span>
                              <FileUp
                                className="size-3.5 text-[var(--accent-strong)]"
                                strokeWidth={1.75}
                              />
                            </div>
                          </div>
                        )}

                        {step.id === "review" && (
                          <div className="space-y-1.5 text-[11px]">
                            <div className="flex items-center justify-between rounded-[8px] bg-[var(--surface)] px-2.5 py-1">
                              <span className="font-medium text-foreground">
                                Schema Check
                              </span>
                              <span className="inline-flex size-4 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
                                <Check className="size-2.5" strokeWidth={2.5} />
                              </span>
                            </div>
                            <div className="flex items-center justify-between rounded-[8px] bg-[var(--surface)] px-2.5 py-1">
                              <span className="font-medium text-foreground">
                                Feature Mapping
                              </span>
                              <span className="inline-flex size-4 items-center justify-center rounded-full bg-emerald-100 text-emerald-700">
                                <Check className="size-2.5" strokeWidth={2.5} />
                              </span>
                            </div>
                            <div className="flex items-center justify-between px-1 pt-0.5 text-[10px] font-medium text-[var(--accent-deep)]">
                              <span>CSV overview</span>
                              <span>Ready</span>
                            </div>
                          </div>
                        )}

                        {step.id === "detect" && (
                          <svg
                            viewBox="0 0 176 74"
                            className="h-[74px] w-full"
                            fill="none"
                          >
                            <line
                              x1="34"
                              y1="37"
                              x2="86"
                              y2="18"
                              stroke="#B9B3F3"
                              strokeWidth="1.5"
                            />
                            <line
                              x1="34"
                              y1="37"
                              x2="86"
                              y2="56"
                              stroke="#B9B3F3"
                              strokeWidth="1.5"
                            />
                            <line
                              x1="86"
                              y1="18"
                              x2="140"
                              y2="37"
                              stroke="#5B53C8"
                              strokeWidth="1.5"
                              strokeDasharray="3 2"
                            />
                            <line
                              x1="86"
                              y1="56"
                              x2="140"
                              y2="37"
                              stroke="#B9B3F3"
                              strokeWidth="1.5"
                            />

                            <circle
                              cx="34"
                              cy="37"
                              r="11"
                              fill="#FFFFFF"
                              stroke="#B9B3F3"
                              strokeWidth="1.5"
                            />
                            <circle cx="34" cy="37" r="3.5" fill="#5B53C8" />

                            <circle
                              cx="86"
                              cy="18"
                              r="10"
                              fill="#FFFFFF"
                              stroke="#5B53C8"
                              strokeWidth="1.5"
                            />
                            <circle cx="86" cy="18" r="3" fill="#5B53C8" />

                            <circle
                              cx="86"
                              cy="56"
                              r="10"
                              fill="#FFFFFF"
                              stroke="#B9B3F3"
                              strokeWidth="1.5"
                            />
                            <circle cx="86" cy="56" r="3" fill="#7F77DD" />

                            <circle
                              cx="140"
                              cy="37"
                              r="11"
                              fill="#ECEBFB"
                              stroke="#5B53C8"
                              strokeWidth="1.5"
                            />
                            <circle cx="140" cy="37" r="3.5" fill="#3C3489" />

                            <text
                              x="34"
                              y="63"
                              textAnchor="middle"
                              fill="#6B6880"
                              fontSize="8.5"
                              fontWeight="500"
                            >
                              Payment
                            </text>
                            <text
                              x="140"
                              y="63"
                              textAnchor="middle"
                              fill="#3C3489"
                              fontSize="8.5"
                              fontWeight="600"
                            >
                              Linked
                            </text>
                          </svg>
                        )}

                        {step.id === "results" && (
                          <div className="space-y-2 text-[11px]">
                            <div className="flex items-center justify-between rounded-[9px] border border-emerald-200 bg-emerald-50/90 px-2.5 py-1.5 font-semibold text-emerald-700">
                              <span className="inline-flex items-center gap-1.5">
                                <span className="size-2 rounded-full bg-emerald-500" />
                                SAFE
                              </span>
                              <span className="text-[10px] font-medium text-emerald-600">
                                Normal
                              </span>
                            </div>
                            <div className="flex items-center justify-between rounded-[9px] border border-rose-200 bg-rose-50/90 px-2.5 py-1.5 font-semibold text-rose-700">
                              <span className="inline-flex items-center gap-1.5">
                                <span className="size-2 rounded-full bg-rose-500" />
                                HIGH RISK
                              </span>
                              <span className="text-[10px] font-medium text-rose-600">
                                Flagged
                              </span>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* 4. About Section */}
      <section
        id="about"
        className="scroll-mt-24 rounded-[26px] border border-border bg-[var(--surface)]/95 px-6 py-9 shadow-[0_14px_40px_-28px_rgba(60,52,137,0.16)] sm:px-10 sm:py-11"
      >
        <div className="grid items-center gap-8 lg:grid-cols-12 lg:gap-10">
          {/* Left: Existing About Content & Intended Audience */}
          <div className="lg:col-span-8">
            <div className="max-w-3xl space-y-3 text-left">
              <h2 className="fg-heading">
                About FinGuard AI
              </h2>
              <p className="fg-description">
                FinGuard AI is a college project developed to explore how AI can
                help identify potentially suspicious payment transactions. It
                allows users to check individual payments or upload transaction
                data and understand why certain transactions may be risky.
              </p>
            </div>

            <div className="mt-8 border-t border-border pt-7">
              <h3 className="text-left text-[13px] font-semibold tracking-[0.08em] text-[var(--accent-strong)] uppercase">
                Who Is It For?
              </h3>

              <div className="mt-5 grid grid-cols-1 gap-6 md:grid-cols-3 md:gap-8">
                {INTENDED_AUDIENCES.map((audience) => {
                  const Icon = audience.icon;
                  return (
                    <div
                      key={audience.title}
                      className="flex items-start gap-3.5 text-left md:border-l md:border-border/80 md:pl-7 first:md:border-l-0 first:md:pl-0"
                    >
                      <span className="mt-0.5 inline-flex size-10 shrink-0 items-center justify-center rounded-[12px] border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                        <Icon
                          className="size-[18px]"
                          strokeWidth={1.75}
                          aria-hidden="true"
                        />
                      </span>
                      <div className="min-w-0">
                        <h4 className="text-[15px] font-semibold text-foreground">
                          {audience.title}
                        </h4>
                        <p className="mt-1 text-[13px] leading-[20px] font-normal text-muted-foreground">
                          {audience.description}
                        </p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Right: Compact Payment Protection & Screening Visual */}
          <div className="flex justify-center lg:col-span-4 lg:justify-end">
            <div className="w-full max-w-[280px] rounded-[20px] border border-[var(--color-14)] bg-[var(--accent-soft)]/35 p-4">
              <svg
                viewBox="0 0 260 216"
                className="h-auto w-full"
                fill="none"
                aria-hidden="true"
              >
                {/* Concentric protection rings */}
                <circle
                  cx="130"
                  cy="108"
                  r="88"
                  stroke="#D9D5F7"
                  strokeWidth="1.2"
                  strokeDasharray="4 4"
                />
                <circle cx="130" cy="108" r="64" fill="#ECEBFB" opacity="0.7" />

                {/* Back transaction slip */}
                <rect
                  x="44"
                  y="38"
                  width="136"
                  height="86"
                  rx="14"
                  fill="#FFFFFF"
                  stroke="#D9D5F7"
                  strokeWidth="1.5"
                />
                <rect
                  x="58"
                  y="54"
                  width="46"
                  height="6"
                  rx="3"
                  fill="#B9B3F3"
                />
                <rect
                  x="58"
                  y="68"
                  width="74"
                  height="5"
                  rx="2.5"
                  fill="#E9E6F5"
                />

                {/* Front screened payment card */}
                <rect
                  x="30"
                  y="80"
                  width="144"
                  height="90"
                  rx="15"
                  fill="#FFFFFF"
                  stroke="#B9B3F3"
                  strokeWidth="1.6"
                />
                <rect
                  x="44"
                  y="96"
                  width="24"
                  height="16"
                  rx="4"
                  fill="#ECEBFB"
                  stroke="#B9B3F3"
                  strokeWidth="1.2"
                />
                <rect
                  x="44"
                  y="126"
                  width="68"
                  height="6"
                  rx="3"
                  fill="#3C3489"
                  opacity="0.78"
                />
                <rect
                  x="44"
                  y="139"
                  width="44"
                  height="5"
                  rx="2.5"
                  fill="#A3A1B3"
                  opacity="0.55"
                />

                {/* Screening status pills */}
                <rect
                  x="44"
                  y="180"
                  width="74"
                  height="22"
                  rx="11"
                  fill="#ECFDF5"
                  stroke="#A6E3CD"
                  strokeWidth="1.2"
                />
                <circle cx="57" cy="191" r="4" fill="#10B981" />
                <rect
                  x="67"
                  y="188.5"
                  width="38"
                  height="5"
                  rx="2.5"
                  fill="#047857"
                  opacity="0.65"
                />

                <rect
                  x="128"
                  y="180"
                  width="80"
                  height="22"
                  rx="11"
                  fill="#FFF1F2"
                  stroke="#F3C1D3"
                  strokeWidth="1.2"
                />
                <circle cx="141" cy="191" r="4" fill="#E11D48" />
                <rect
                  x="151"
                  y="188.5"
                  width="44"
                  height="5"
                  rx="2.5"
                  fill="#BE123C"
                  opacity="0.65"
                />

                {/* Central-right protective shield badge */}
                <path
                  d="M192 58L154 74v28c0 25.8 16.2 49.2 38 56 21.8-6.8 38-30.2 38-56V74L192 58z"
                  fill="#5B53C8"
                />
                <path
                  d="M192 65L161 78.2v23.6c0 21.5 13.2 41 31 46.8 17.8-5.8 31-25.3 31-46.8V78.2L192 65z"
                  fill="#FFFFFF"
                  opacity="0.12"
                />
                <path
                  d="M178.5 107.5l8.5 8.5 18-18.5"
                  stroke="#FFFFFF"
                  strokeWidth="3.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </div>
          </div>
        </div>
      </section>

      <CheckFraudModal open={checkModalOpen} onOpenChange={setCheckModalOpen} />
    </div>
  );
}
