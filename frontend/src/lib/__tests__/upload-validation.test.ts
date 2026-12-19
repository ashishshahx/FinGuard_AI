import { describe, expect, it } from "vitest";
import { MAX_UPLOAD_SIZE_BYTES } from "@/lib/constants";
import { formatFileSize, validateCsvFile } from "@/lib/upload-validation";

describe("validateCsvFile", () => {
  it("rejects null selection", () => {
    const res = validateCsvFile(null);
    expect(res.valid).toBe(false);
    expect(res.error).toContain("select a CSV");
  });

  it("rejects unsupported file extensions", () => {
    const file = new File(["a,b\n1,2"], "notes.txt", { type: "text/plain" });
    const res = validateCsvFile(file);
    expect(res.valid).toBe(false);
    expect(res.error).toContain("Unsupported file format");
  });

  it("rejects 0-byte empty CSV files", () => {
    const file = new File([""], "empty.csv", { type: "text/csv" });
    const res = validateCsvFile(file);
    expect(res.valid).toBe(false);
    expect(res.error).toContain("empty");
  });

  it("rejects files exceeding 200 MB limit", () => {
    const oversized = {
      name: "huge.csv",
      size: MAX_UPLOAD_SIZE_BYTES + 1024,
    } as File;
    const res = validateCsvFile(oversized);
    expect(res.valid).toBe(false);
    expect(res.error).toContain("200 MB");
  });

  it("accepts valid .csv and .CSV files within size limits", () => {
    const okLower = new File(["a,b\n1,2\n"], "sample.csv", { type: "text/csv" });
    const okUpper = new File(["a,b\n1,2\n"], "SAMPLE.CSV", { type: "text/csv" });
    expect(validateCsvFile(okLower)).toEqual({ valid: true });
    expect(validateCsvFile(okUpper)).toEqual({ valid: true });
  });
});

describe("formatFileSize", () => {
  it("formats bytes, kilobytes, and megabytes cleanly", () => {
    expect(formatFileSize(512)).toBe("512 B");
    expect(formatFileSize(2048)).toBe("2.0 KB");
    expect(formatFileSize(5 * 1024 * 1024)).toBe("5.00 MB");
  });
});
