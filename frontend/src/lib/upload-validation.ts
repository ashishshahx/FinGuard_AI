import {
  MAX_UPLOAD_SIZE_BYTES,
  MAX_UPLOAD_SIZE_MB,
  SUPPORTED_UPLOAD_EXTENSIONS,
} from "@/lib/constants";

export interface FileValidationResult {
  valid: boolean;
  error?: string;
}

export function validateCsvFile(file: File | null): FileValidationResult {
  if (!file) {
    return {
      valid: false,
      error: "Please select a CSV file before submitting.",
    };
  }

  const lowerName = file.name.toLowerCase();
  const hasSupportedExt = SUPPORTED_UPLOAD_EXTENSIONS.some((ext) =>
    lowerName.endsWith(ext)
  );

  if (!hasSupportedExt) {
    return {
      valid: false,
      error: `Unsupported file format for "${file.name}". Please choose a ${SUPPORTED_UPLOAD_EXTENSIONS.join(", ")} file.`,
    };
  }

  if (file.size === 0) {
    return {
      valid: false,
      error: `The selected file "${file.name}" is empty (0 bytes).`,
    };
  }

  if (file.size > MAX_UPLOAD_SIZE_BYTES) {
    return {
      valid: false,
      error: `File "${file.name}" (${formatFileSize(file.size)}) is larger than the ${MAX_UPLOAD_SIZE_MB} MB upload limit.`,
    };
  }

  return { valid: true };
}

export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}
