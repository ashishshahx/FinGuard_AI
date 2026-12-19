export const APP_NAME = "FinGuard AI";
export const APP_CATEGORY =
  "AI Financial Fraud Detection & Connection Analysis";
export const APP_DESCRIPTION =
  "An easy-to-use fraud detection platform for spotting suspicious payments, connected fraud groups, and clear decision reasons.";

export const API_BASE_URL = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export const DEFAULT_REQUEST_TIMEOUT_MS = 25_000;
export const HEAVY_REQUEST_TIMEOUT_MS = 120_000;
export const UPLOAD_REQUEST_TIMEOUT_MS = 120_000;

export const MAX_UPLOAD_SIZE_MB = 200;
export const MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024;
export const SUPPORTED_UPLOAD_EXTENSIONS = [".csv"] as const;

/** Matches utils/config.py FRAUD_THRESHOLD = 0.50 */
export const DEFAULT_FRAUD_THRESHOLD = 0.5;
