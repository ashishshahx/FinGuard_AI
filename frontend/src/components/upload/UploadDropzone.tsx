"use client";

import { useRef, useState, type DragEvent, type KeyboardEvent } from "react";
import { FileSpreadsheet, Replace, Trash2, UploadCloud } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { MAX_UPLOAD_SIZE_MB, SUPPORTED_UPLOAD_EXTENSIONS } from "@/lib/constants";
import { formatFileSize } from "@/lib/upload-validation";
import { cn } from "@/lib/utils";

interface UploadDropzoneProps {
  selectedFile: File | null;
  disabled?: boolean;
  validationError?: string | null;
  isUploading?: boolean;
  uploadProgress?: number;
  statusLabel?: string;
  onFileSelect: (file: File | null) => void;
}

export function UploadDropzone({
  selectedFile,
  disabled = false,
  validationError,
  isUploading = false,
  uploadProgress = 0,
  statusLabel,
  onFileSelect,
}: UploadDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const openFilePicker = () => {
    if (disabled) return;
    inputRef.current?.click();
  };

  const handleDragOver = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    if (!disabled && !isDragging) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragging(false);
    if (disabled) return;
    const droppedFile = event.dataTransfer.files?.[0] ?? null;
    if (droppedFile) {
      onFileSelect(droppedFile);
    }
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLDivElement>) => {
    if (disabled) return;
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      openFilePicker();
    }
  };

  return (
    <div className="space-y-3">
      <input
        ref={inputRef}
        type="file"
        accept=".csv,text/csv"
        disabled={disabled}
        className="sr-only"
        aria-label="Choose CSV dataset file"
        onChange={(event) => {
          const file = event.target.files?.[0] ?? null;
          onFileSelect(file);
          event.target.value = "";
        }}
      />

      {!selectedFile ? (
        <div
          role="button"
          tabIndex={disabled ? -1 : 0}
          aria-disabled={disabled}
          aria-label="Upload CSV dataset by clicking or dragging and dropping a file"
          onClick={openFilePicker}
          onKeyDown={handleKeyDown}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          className={cn(
            "group relative flex cursor-pointer flex-col items-center justify-center overflow-hidden rounded-xl border border-dashed px-6 py-7 text-center transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
            isDragging
              ? "border-[var(--accent-strong)] bg-[var(--accent-soft)]/70"
              : "border-[var(--color-9)]/80 bg-[var(--accent-soft)]/25 hover:border-[var(--accent-strong)] hover:bg-[var(--accent-soft)]/45",
            validationError && "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)]/30",
            disabled && "pointer-events-none opacity-60"
          )}
        >
          <div className="mb-2.5 flex size-10 items-center justify-center rounded-xl border border-[var(--color-9)]/60 bg-[var(--accent-soft)] text-[var(--accent-deep)] transition-transform duration-150 group-hover:scale-105">
            <UploadCloud className="size-5" strokeWidth={1.75} aria-hidden="true" />
          </div>
          <p className="text-sm font-medium text-foreground sm:text-[15px]">
            Drag and drop a CSV file here, or{" "}
            <span className="font-semibold text-[var(--accent-strong)] underline-offset-4 group-hover:underline">
              browse your computer
            </span>
          </p>
          <div className="mt-2 flex flex-wrap items-center justify-center gap-2 text-xs text-muted-foreground">
            <Badge variant="outline" className="bg-[var(--surface)] font-mono text-xs">
              Format: {SUPPORTED_UPLOAD_EXTENSIONS.join(", ")}
            </Badge>
            <Badge variant="outline" className="bg-[var(--surface)] font-mono text-xs">
              Max size: {MAX_UPLOAD_SIZE_MB} MB
            </Badge>
          </div>
        </div>
      ) : (
        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          className={cn(
            "flex flex-col gap-3 rounded-xl border p-4 transition-colors duration-150",
            isDragging
              ? "border-[var(--accent-strong)] bg-[var(--accent-soft)]/60"
              : "border-border bg-[var(--surface-2)]/35",
            validationError && "border-[var(--status-fraud-border)] bg-[var(--status-fraud-muted)]/25"
          )}
        >
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex min-w-0 items-center gap-3">
              <div className="flex size-10 shrink-0 items-center justify-center rounded-xl border border-[var(--color-9)]/60 bg-[var(--accent-soft)] text-[var(--accent-deep)]">
                <FileSpreadsheet className="size-5" strokeWidth={1.75} aria-hidden="true" />
              </div>
              <div className="min-w-0">
                <p className="truncate font-mono text-sm font-semibold text-foreground sm:text-[15px]">
                  {selectedFile.name}
                </p>
                <p className="text-[13px] text-muted-foreground">
                  {formatFileSize(selectedFile.size)} &middot;{" "}
                  <span
                    className={cn(
                      "font-medium",
                      validationError
                        ? "text-[var(--status-fraud)]"
                        : isUploading
                        ? "text-[var(--accent-deep)]"
                        : "text-foreground/80"
                    )}
                  >
                    {validationError
                      ? "Validation error"
                      : isUploading
                      ? `Uploading (${uploadProgress}%)`
                      : statusLabel ?? "Ready to inspect"}
                  </span>
                </p>
              </div>
            </div>

            <div className="flex shrink-0 items-center gap-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                disabled={disabled}
                onClick={openFilePicker}
                className="rounded-full"
              >
                <Replace className="size-3.5" aria-hidden="true" />
                <span>Replace</span>
              </Button>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                disabled={disabled}
                onClick={() => onFileSelect(null)}
                className="rounded-full text-muted-foreground hover:text-[var(--status-fraud)]"
              >
                <Trash2 className="size-3.5" aria-hidden="true" />
                <span>Remove</span>
              </Button>
            </div>
          </div>

          {isUploading && (
            <div className="h-1.5 w-full overflow-hidden rounded-full bg-[var(--color-14)]">
              <div
                className="h-full bg-[var(--accent-strong)] transition-all duration-200"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
