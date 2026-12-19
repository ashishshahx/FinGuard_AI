"use client";

import { useRef, useState, type FormEvent } from "react";
import { AlertCircle, Loader2, Upload } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { UploadDropzone } from "@/components/upload/UploadDropzone";
import { OverwriteConfirmDialog } from "@/components/upload/OverwriteConfirmDialog";
import { StoredDatasetsPanel } from "@/components/upload/StoredDatasetsPanel";
import { UploadResultPanel } from "@/components/upload/UploadResultPanel";
import { useBackendStatus } from "@/hooks/useBackendStatus";
import { ApiError, apiClient, type DatasetSaveTarget } from "@/lib/api";
import { validateCsvFile } from "@/lib/upload-validation";
import type { DatasetUploadResponse } from "@/types/api";

export function UploadWorkspace() {
  const { datasets, refresh, setSelectedDataset } = useBackendStatus();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [saveAs, setSaveAs] = useState<DatasetSaveTarget>("none");
  const [previewRows, setPreviewRows] = useState<number>(10);
  const [clientError, setClientError] = useState<string | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number>(0);
  const [result, setResult] = useState<DatasetUploadResponse | null>(null);
  const [confirmTarget, setConfirmTarget] = useState<
    "uploaded_data.csv" | "processed.csv" | null
  >(null);

  const submitInFlightRef = useRef(false);

  const handleFileSelect = (file: File | null) => {
    setSelectedFile(file);
    setApiError(null);
    setResult(null);

    if (!file) {
      setClientError(null);
      return;
    }

    const check = validateCsvFile(file);
    setClientError(check.valid ? null : (check.error ?? "Invalid file."));
  };

  const executeUpload = async (confirmOverwrite: boolean) => {
    if (submitInFlightRef.current) return;

    const check = validateCsvFile(selectedFile);
    if (!check.valid || !selectedFile) {
      setClientError(check.error ?? "Please select a valid CSV file.");
      return;
    }

    submitInFlightRef.current = true;
    setIsSubmitting(true);
    setUploadProgress(0);
    setClientError(null);
    setApiError(null);

    try {
      const response = await apiClient.uploadDataset({
        file: selectedFile,
        saveAs,
        confirmOverwrite,
        previewRows,
        onProgress: (pct) => setUploadProgress(pct),
      });

      setResult(response);
      setConfirmTarget(null);
      if (response.saved) {
        if (response.saved_as) {
          setSelectedDataset(response.saved_as);
        }
        await refresh();
      }
    } catch (error: unknown) {
      if (error instanceof ApiError) {
        if (
          error.status === 409 &&
          error.code === "OVERWRITE_CONFIRMATION_REQUIRED" &&
          (saveAs === "uploaded_data.csv" || saveAs === "processed.csv")
        ) {
          setConfirmTarget(saveAs);
          return;
        }
        setApiError(error.message);
      } else {
        setApiError("An unexpected error occurred during upload.");
      }
    } finally {
      submitInFlightRef.current = false;
      setIsSubmitting(false);
    }
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (submitInFlightRef.current) return;

    const check = validateCsvFile(selectedFile);
    if (!check.valid) {
      setClientError(check.error ?? "Please select a valid CSV file.");
      return;
    }

    // Require explicit confirmation before overwriting processed.csv or an existing uploaded_data.csv
    const targetExists = datasets.some(
      (d) => d.name === saveAs && d.available
    );
    if (saveAs === "processed.csv" || (saveAs === "uploaded_data.csv" && targetExists)) {
      setConfirmTarget(saveAs);
      return;
    }

    void executeUpload(false);
  };

  const activeError = clientError || apiError;

  return (
    <div className="space-y-5">
      <StoredDatasetsPanel />

      <Card className="border-border/90 bg-[var(--surface)] shadow-none">
        <CardHeader className="border-b border-border/70 pb-3.5">
          <CardTitle>Upload &amp; Validate CSV Dataset</CardTitle>
          <CardDescription>
            Inspect rows, missing values, and GAT scoring compatibility before
            optionally saving the file to the server.
          </CardDescription>
        </CardHeader>

        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-5" noValidate>
            <UploadDropzone
              selectedFile={selectedFile}
              disabled={isSubmitting}
              validationError={clientError}
              isUploading={isSubmitting}
              uploadProgress={uploadProgress}
              statusLabel={
                result && result.file_name === selectedFile?.name
                  ? result.saved
                    ? `Saved as ${result.saved_as}`
                    : "Previewed & validated"
                  : "Ready to inspect"
              }
              onFileSelect={handleFileSelect}
            />

            <div className="grid gap-4 rounded-xl border border-border/80 bg-[var(--surface-2)]/30 p-4 sm:grid-cols-2 sm:items-start">
              <div className="space-y-1.5">
                <label
                  htmlFor="save-target-select"
                  className="block text-[13px] font-semibold text-foreground"
                >
                  Save Option
                </label>
                <select
                  id="save-target-select"
                  value={saveAs}
                  disabled={isSubmitting}
                  onChange={(e) => setSaveAs(e.target.value as DatasetSaveTarget)}
                  className="fg-select h-11"
                >
                  <option value="none">Preview only (do not save to server)</option>
                  <option value="uploaded_data.csv">
                    Save as extra dataset (uploaded_data.csv)
                  </option>
                  <option value="processed.csv">
                    Replace main dataset (processed.csv)
                  </option>
                </select>
                <p className="text-[11.5px] leading-4 text-muted-foreground">
                  {saveAs === "none"
                    ? "Preview-only validates columns and displays sample rows without changing server datasets."
                    : saveAs === "uploaded_data.csv"
                    ? "Saves this file to the server as uploaded_data.csv alongside processed.csv."
                    : "Replaces the main processed.csv dataset after confirmation (backs up the previous file)."}
                </p>
              </div>

              <div className="space-y-1.5">
                <label
                  htmlFor="preview-rows-select"
                  className="block text-[13px] font-semibold text-foreground"
                >
                  Preview Rows
                </label>
                <select
                  id="preview-rows-select"
                  value={previewRows}
                  disabled={isSubmitting}
                  onChange={(e) => setPreviewRows(Number(e.target.value))}
                  className="fg-select h-11"
                >
                  {[5, 10, 20, 30, 50].map((val) => (
                    <option key={val} value={val}>
                      {val} rows
                    </option>
                  ))}
                </select>
                <p className="text-[11.5px] leading-4 text-muted-foreground">
                  Controls how many sample rows appear in the inspection preview below.
                </p>
              </div>
            </div>

            {isSubmitting && (
              <div className="space-y-1.5" aria-live="polite">
                <div className="flex items-center justify-between text-[13px] text-muted-foreground">
                  <span>
                    {uploadProgress < 100
                      ? "Uploading file to FinGuard AI..."
                      : "Reading file and checking columns..."}
                  </span>
                  <span className="font-mono">{uploadProgress}%</span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-muted">
                  <div
                    className="h-full bg-primary transition-all duration-200"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
              </div>
            )}

            {activeError && (
              <div
                role="alert"
                className="flex items-start gap-2.5 rounded-xl border border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)] p-3.5 text-sm text-[var(--status-fraud)]"
              >
                <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
                <span>{activeError}</span>
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
              <p className="text-[13px] text-muted-foreground">
                Supported: CSV files up to 200 MB. Your existing saved data is
                not changed unless you choose to save.
              </p>
              <Button
                type="submit"
                disabled={isSubmitting}
                className="h-10 rounded-full px-5"
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="size-4 animate-spin" aria-hidden="true" />
                    <span>Reading file...</span>
                  </>
                ) : (
                  <>
                    <Upload className="size-4" aria-hidden="true" />
                    <span>
                      {saveAs === "none"
                        ? "Preview File"
                        : "Upload & Save File"}
                    </span>
                  </>
                )}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      {result && <UploadResultPanel result={result} />}

      {confirmTarget && (
        <OverwriteConfirmDialog
          open={confirmTarget !== null}
          targetName={confirmTarget}
          submitting={isSubmitting}
          onCancel={() => setConfirmTarget(null)}
          onConfirm={() => void executeUpload(true)}
        />
      )}
    </div>
  );
}
