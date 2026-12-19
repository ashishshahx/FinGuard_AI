"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { ApiError, apiClient } from "@/lib/api";
import type { DatasetItem, HealthResponse } from "@/types/api";

export type BackendConnectionState = "checking" | "connected" | "disconnected";

const DATASET_STORAGE_KEY = "finguard_selected_dataset";

export interface BackendStatusValue {
  connectionState: BackendConnectionState;
  health: HealthResponse | null;
  datasets: DatasetItem[];
  selectedDataset: string;
  setSelectedDataset: (dataset: string) => void;
  errorMessage: string | null;
  lastCheckedAt: Date | null;
  refresh: () => Promise<void>;
}

const BackendStatusContext = createContext<BackendStatusValue | null>(null);

export function BackendStatusProvider({ children }: { children: ReactNode }) {
  const [connectionState, setConnectionState] =
    useState<BackendConnectionState>("checking");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [datasets, setDatasets] = useState<DatasetItem[]>([]);
  const [selectedDataset, setSelectedDatasetState] = useState<string>("");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [lastCheckedAt, setLastCheckedAt] = useState<Date | null>(null);
  const isMountedRef = useRef(true);

  const setSelectedDataset = useCallback((dataset: string) => {
    setSelectedDatasetState(dataset);
    if (typeof window !== "undefined") {
      try {
        if (dataset) {
          window.sessionStorage.setItem(DATASET_STORAGE_KEY, dataset);
        } else {
          window.sessionStorage.removeItem(DATASET_STORAGE_KEY);
        }
      } catch {
        // Ignore storage errors in restricted contexts
      }
    }
  }, []);

  const checkBackend = useCallback(async () => {
    setConnectionState((prev) => (prev === "connected" ? prev : "checking"));
    try {
      const [healthRes, datasetsRes] = await Promise.all([
        apiClient.getHealth({ timeoutMs: 8000 }),
        apiClient.getDatasets({ timeoutMs: 8000 }),
      ]);

      if (!isMountedRef.current) return;
      setHealth(healthRes);
      setDatasets(datasetsRes.datasets);

      const available = datasetsRes.datasets.filter((d) => d.available);
      let stored = "";
      if (typeof window !== "undefined") {
        try {
          stored = window.sessionStorage.getItem(DATASET_STORAGE_KEY) ?? "";
        } catch {
          stored = "";
        }
      }
      setSelectedDatasetState((prev) => {
        if (prev && available.some((d) => d.name === prev)) return prev;
        if (stored && available.some((d) => d.name === stored)) return stored;
        return (
          available.find((d) => d.name === "processed.csv")?.name ??
          available[0]?.name ??
          ""
        );
      });

      setErrorMessage(null);
      setConnectionState("connected");
      setLastCheckedAt(new Date());
    } catch (error: unknown) {
      if (!isMountedRef.current) return;
      setHealth(null);
      setDatasets([]);
      setConnectionState("disconnected");
      setLastCheckedAt(new Date());
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("Could not connect to the FinGuard AI server.");
      }
    }
  }, []);

  useEffect(() => {
    isMountedRef.current = true;
    void checkBackend();
    return () => {
      isMountedRef.current = false;
    };
  }, [checkBackend]);

  return (
    <BackendStatusContext.Provider
      value={{
        connectionState,
        health,
        datasets,
        selectedDataset,
        setSelectedDataset,
        errorMessage,
        lastCheckedAt,
        refresh: checkBackend,
      }}
    >
      {children}
    </BackendStatusContext.Provider>
  );
}

export function useBackendStatus(): BackendStatusValue {
  const context = useContext(BackendStatusContext);
  if (!context) {
    throw new Error(
      "useBackendStatus must be used within a BackendStatusProvider."
    );
  }
  return context;
}
