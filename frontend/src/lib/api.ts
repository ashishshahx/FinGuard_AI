import {
  API_BASE_URL,
  DEFAULT_REQUEST_TIMEOUT_MS,
  HEAVY_REQUEST_TIMEOUT_MS,
  UPLOAD_REQUEST_TIMEOUT_MS,
} from "@/lib/constants";
import type {
  ApiErrorResponse,
  BatchPredictRequest,
  BatchPredictResponse,
  CustomPredictRequest,
  DatasetListResponse,
  DatasetUploadResponse,
  EDACorrelationResponse,
  EDADistributionsResponse,
  EDAFeatureResponse,
  EDASummaryResponse,
  ExplainRequest,
  ExplainResponse,
  GraphLayoutType,
  GraphNetworkResponse,
  HealthResponse,
  SinglePredictRequest,
  SinglePredictResponse,
  TransactionDetailResponse,
  TransactionListResponse,
} from "@/types/api";

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details?: unknown;
  readonly isNetworkError: boolean;
  readonly isTimeout: boolean;

  constructor(params: {
    message: string;
    status?: number;
    code?: string;
    details?: unknown;
    isNetworkError?: boolean;
    isTimeout?: boolean;
  }) {
    super(params.message);
    this.name = "ApiError";
    this.status = params.status ?? 0;
    this.code = params.code ?? "API_ERROR";
    this.details = params.details;
    this.isNetworkError = params.isNetworkError ?? false;
    this.isTimeout = params.isTimeout ?? false;
  }
}

export interface RequestOptions extends Omit<RequestInit, "body"> {
  timeoutMs?: number;
}

function isApiErrorResponse(value: unknown): value is ApiErrorResponse {
  if (typeof value !== "object" || value === null) return false;
  const record = value as Record<string, unknown>;
  if (typeof record.error !== "object" || record.error === null) return false;
  const err = record.error as Record<string, unknown>;
  return typeof err.message === "string" && typeof err.code === "string";
}

function buildUrl(path: string): string {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE_URL}${normalizedPath}`;
}

async function parseErrorBody(response: Response): Promise<{
  code: string;
  message: string;
  details?: unknown;
}> {
  const fallback = {
    code: `HTTP_${response.status}`,
    message: response.statusText || `Request failed with status ${response.status}`,
  };

  try {
    const contentType = response.headers.get("content-type") ?? "";
    if (contentType.includes("application/json")) {
      const json: unknown = await response.json();
      if (isApiErrorResponse(json)) {
        return {
          code: json.error.code,
          message: json.error.message,
          details: json.error.details,
        };
      }
      if (
        typeof json === "object" &&
        json !== null &&
        "detail" in json &&
        typeof (json as { detail: unknown }).detail === "string"
      ) {
        return {
          code: `HTTP_${response.status}`,
          message: (json as { detail: string }).detail,
        };
      }
    } else {
      const text = await response.text();
      if (text.trim()) {
        return { code: `HTTP_${response.status}`, message: text.trim() };
      }
    }
  } catch {
    return fallback;
  }
  return fallback;
}

async function executeRequest<T>(
  path: string,
  init: RequestInit & { timeoutMs?: number } = {}
): Promise<T> {
  const { timeoutMs = DEFAULT_REQUEST_TIMEOUT_MS, headers, ...rest } = init;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(buildUrl(path), {
      ...rest,
      headers,
      signal: controller.signal,
    });

    if (!response.ok) {
      const parsed = await parseErrorBody(response);
      throw new ApiError({
        status: response.status,
        code: parsed.code,
        message: parsed.message,
        details: parsed.details,
      });
    }

    const contentType = response.headers.get("content-type") ?? "";
    if (!contentType.includes("application/json")) {
      return (await response.text()) as unknown as T;
    }

    return (await response.json()) as T;
  } catch (error: unknown) {
    if (error instanceof ApiError) {
      throw error;
    }
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiError({
        message: `The server took longer than ${Math.round(timeoutMs / 1000)}s to respond. Please try again.`,
        code: "REQUEST_TIMEOUT",
        isTimeout: true,
      });
    }
    throw new ApiError({
      message:
        error instanceof Error
          ? error.message
          : "Could not reach the FinGuard AI server. Please make sure it is running.",
      code: "NETWORK_ERROR",
      isNetworkError: true,
    });
  } finally {
    clearTimeout(timeoutId);
  }
}

export type DatasetSaveTarget = "none" | "uploaded_data.csv" | "processed.csv";

export interface UploadDatasetParams {
  file: File;
  saveAs?: DatasetSaveTarget;
  confirmOverwrite?: boolean;
  previewRows?: number;
  timeoutMs?: number;
  onProgress?: (percent: number) => void;
}

function parseRawErrorPayload(
  status: number,
  statusText: string,
  responseText: string
): { code: string; message: string; details?: unknown } {
  const fallback = {
    code: `HTTP_${status}`,
    message: statusText || `Request failed with status ${status}`,
  };
  if (!responseText.trim()) return fallback;
  try {
    const parsed: unknown = JSON.parse(responseText);
    if (isApiErrorResponse(parsed)) {
      return {
        code: parsed.error.code,
        message: parsed.error.message,
        details: parsed.error.details,
      };
    }
    if (
      typeof parsed === "object" &&
      parsed !== null &&
      "detail" in parsed &&
      typeof (parsed as { detail: unknown }).detail === "string"
    ) {
      return {
        code: `HTTP_${status}`,
        message: (parsed as { detail: string }).detail,
      };
    }
  } catch {
    return { code: `HTTP_${status}`, message: responseText.trim() };
  }
  return fallback;
}

function uploadWithProgress(
  path: string,
  formData: FormData,
  timeoutMs: number,
  onProgress?: (percent: number) => void
): Promise<DatasetUploadResponse> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", buildUrl(path));
    xhr.timeout = timeoutMs;
    xhr.setRequestHeader("Accept", "application/json");

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && event.total > 0 && onProgress) {
        const pct = Math.min(100, Math.round((event.loaded / event.total) * 100));
        onProgress(pct);
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          resolve(JSON.parse(xhr.responseText) as DatasetUploadResponse);
        } catch {
          reject(
            new ApiError({
              status: xhr.status,
              code: "INVALID_RESPONSE",
              message: "The server sent an unreadable response. Please try again.",
            })
          );
        }
        return;
      }

      const parsed = parseRawErrorPayload(
        xhr.status,
        xhr.statusText,
        xhr.responseText
      );
      reject(
        new ApiError({
          status: xhr.status,
          code: parsed.code,
          message: parsed.message,
          details: parsed.details,
        })
      );
    };

    xhr.ontimeout = () => {
      reject(
        new ApiError({
          message: `File upload timed out after ${Math.round(timeoutMs / 1000)}s. Please try a smaller file or retry.`,
          code: "REQUEST_TIMEOUT",
          isTimeout: true,
        })
      );
    };

    xhr.onerror = () => {
      reject(
        new ApiError({
          message:
            "Could not connect while uploading your file. Please check that the server is running.",
          code: "NETWORK_ERROR",
          isNetworkError: true,
        })
      );
    };

    xhr.send(formData);
  });
}

export const apiClient = {
  get<T>(path: string, options: RequestOptions = {}): Promise<T> {
    return executeRequest<T>(path, {
      ...options,
      method: "GET",
      headers: {
        Accept: "application/json",
        ...options.headers,
      },
    });
  },

  postJson<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {}
  ): Promise<T> {
    return executeRequest<T>(path, {
      ...options,
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        ...options.headers,
      },
      body: JSON.stringify(body),
    });
  },

  postFormData<T>(
    path: string,
    formData: FormData,
    options: RequestOptions = {}
  ): Promise<T> {
    return executeRequest<T>(path, {
      ...options,
      method: "POST",
      headers: {
        Accept: "application/json",
        ...options.headers,
      },
      body: formData,
    });
  },

  getHealth(options?: RequestOptions): Promise<HealthResponse> {
    return this.get<HealthResponse>("/api/health", options);
  },

  getDatasets(options?: RequestOptions): Promise<DatasetListResponse> {
    return this.get<DatasetListResponse>("/api/datasets", options);
  },

  uploadDataset({
    file,
    saveAs = "none",
    confirmOverwrite = false,
    previewRows = 10,
    timeoutMs = UPLOAD_REQUEST_TIMEOUT_MS,
    onProgress,
  }: UploadDatasetParams): Promise<DatasetUploadResponse> {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("save_as", saveAs);
    formData.append("confirm_overwrite", String(confirmOverwrite));
    formData.append("preview_rows", String(previewRows));
    return uploadWithProgress("/api/datasets/upload", formData, timeoutMs, onProgress);
  },

  getEdaSummary(params: {
    dataset: string;
    sampleRows?: number;
    previewRows?: number;
  }): Promise<EDASummaryResponse> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      sample_rows: String(params.sampleRows ?? 20000),
      preview_rows: String(params.previewRows ?? 10),
    });
    return this.get<EDASummaryResponse>(`/api/eda/summary?${qs.toString()}`, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  getEdaDistributions(params: {
    dataset: string;
    sampleRows?: number;
  }): Promise<EDADistributionsResponse> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      sample_rows: String(params.sampleRows ?? 20000),
    });
    return this.get<EDADistributionsResponse>(
      `/api/eda/distributions?${qs.toString()}`,
      { timeoutMs: HEAVY_REQUEST_TIMEOUT_MS }
    );
  },

  getEdaCorrelation(params: {
    dataset: string;
    sampleRows?: number;
    maxColumns?: number;
  }): Promise<EDACorrelationResponse> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      sample_rows: String(params.sampleRows ?? 20000),
      max_columns: String(params.maxColumns ?? 50),
    });
    return this.get<EDACorrelationResponse>(
      `/api/eda/correlation?${qs.toString()}`,
      { timeoutMs: HEAVY_REQUEST_TIMEOUT_MS }
    );
  },

  getEdaFeature(params: {
    dataset: string;
    column: string;
    sampleRows?: number;
    bins?: number;
  }): Promise<EDAFeatureResponse> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      column: params.column,
      sample_rows: String(params.sampleRows ?? 20000),
      bins: String(params.bins ?? 50),
    });
    return this.get<EDAFeatureResponse>(`/api/eda/feature?${qs.toString()}`, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  listTransactions(params: {
    dataset: string;
    page?: number;
    pageSize?: number;
    search?: string;
    fraudOnly?: boolean | null;
  }): Promise<TransactionListResponse> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      page: String(params.page ?? 1),
      page_size: String(params.pageSize ?? 50),
    });
    if (params.search?.trim()) qs.set("search", params.search.trim());
    if (params.fraudOnly === true) qs.set("fraud_only", "true");
    if (params.fraudOnly === false) qs.set("fraud_only", "false");
    return this.get<TransactionListResponse>(`/api/transactions?${qs.toString()}`, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  getTransactionDetail(
    transactionId: number | string,
    dataset: string
  ): Promise<TransactionDetailResponse> {
    const qs = new URLSearchParams({ dataset });
    return this.get<TransactionDetailResponse>(
      `/api/transactions/${encodeURIComponent(String(transactionId))}?${qs.toString()}`
    );
  },

  predictSingle(payload: SinglePredictRequest): Promise<SinglePredictResponse> {
    return this.postJson<SinglePredictResponse>("/api/predict/single", payload, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  predictCustom(payload: CustomPredictRequest): Promise<SinglePredictResponse> {
    return this.postJson<SinglePredictResponse>("/api/predict/custom", payload, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  predictBatch(payload: BatchPredictRequest): Promise<BatchPredictResponse> {
    return this.postJson<BatchPredictResponse>("/api/predict/batch", payload, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  predictBatchUpload(file: File, count = 100): Promise<BatchPredictResponse> {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("count", String(count));
    return this.postFormData<BatchPredictResponse>(
      "/api/predict/batch/upload",
      formData,
      { timeoutMs: UPLOAD_REQUEST_TIMEOUT_MS }
    );
  },

  exportBatchCsv(payload: BatchPredictRequest): Promise<string> {
    return executeRequest<string>("/api/predict/batch/export", {
      method: "POST",
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
      headers: {
        "Content-Type": "application/json",
        Accept: "text/csv",
      },
      body: JSON.stringify(payload),
    });
  },

  exportBatchUploadCsv(file: File, count = 100): Promise<string> {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("count", String(count));
    return executeRequest<string>("/api/predict/batch/upload/export", {
      method: "POST",
      timeoutMs: UPLOAD_REQUEST_TIMEOUT_MS,
      headers: { Accept: "text/csv" },
      body: formData,
    });
  },

  getGraphNetwork(params: {
    dataset: string;
    entityColumn?: string;
    limit?: number;
    layout?: GraphLayoutType;
  }): Promise<GraphNetworkResponse> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      limit: String(params.limit ?? 100),
      layout: params.layout ?? "spring",
    });
    if (params.entityColumn) qs.set("entity_column", params.entityColumn);
    return this.get<GraphNetworkResponse>(`/api/graph/network?${qs.toString()}`, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },

  exportGraphCsv(params: {
    dataset: string;
    entityColumn?: string;
    limit?: number;
  }): Promise<string> {
    const qs = new URLSearchParams({
      dataset: params.dataset,
      limit: String(params.limit ?? 100),
    });
    if (params.entityColumn) qs.set("entity_column", params.entityColumn);
    return executeRequest<string>(`/api/graph/export?${qs.toString()}`, {
      method: "GET",
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
      headers: { Accept: "text/csv" },
    });
  },

  explainTransaction(payload: ExplainRequest): Promise<ExplainResponse> {
    return this.postJson<ExplainResponse>("/api/explain", payload, {
      timeoutMs: HEAVY_REQUEST_TIMEOUT_MS,
    });
  },
};
