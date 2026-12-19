import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiClient } from "@/lib/api";

describe("apiClient error handling", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("parses structured FastAPI error envelopes cleanly", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          error: {
            code: "TRANSACTION_NOT_FOUND",
            message: "TransactionID 999 not found.",
            details: null,
          },
        }),
        {
          status: 404,
          headers: { "Content-Type": "application/json" },
        }
      )
    );

    await expect(apiClient.getTransactionDetail(999, "processed.csv")).rejects.toMatchObject({
      name: "ApiError",
      status: 404,
      code: "TRANSACTION_NOT_FOUND",
      message: "TransactionID 999 not found.",
    });
  });

  it("maps fetch network errors into ApiError with isNetworkError=true", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new TypeError("Failed to fetch"));

    try {
      await apiClient.getHealth();
      throw new Error("Expected ApiError");
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      const apiErr = err as ApiError;
      expect(apiErr.code).toBe("NETWORK_ERROR");
      expect(apiErr.isNetworkError).toBe(true);
    }
  });

  it("maps AbortError into ApiError with isTimeout=true", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(
      new DOMException("The operation was aborted", "AbortError")
    );

    await expect(apiClient.getHealth({ timeoutMs: 1000 })).rejects.toMatchObject({
      code: "REQUEST_TIMEOUT",
      isTimeout: true,
    });
  });
});
