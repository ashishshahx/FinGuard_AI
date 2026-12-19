import { describe, expect, it } from "vitest";
import { buildCsvContent } from "@/lib/csv-export";

describe("buildCsvContent", () => {
  it("builds standard CSV header and rows", () => {
    const csv = buildCsvContent(
      ["transaction_id", "label", "prob"],
      [
        { transaction_id: 101, label: "Non-Fraud", prob: 0.12 },
        { transaction_id: 102, label: "Fraud", prob: 0.89 },
      ]
    );
    expect(csv).toBe(
      "transaction_id,label,prob\n101,Non-Fraud,0.12\n102,Fraud,0.89"
    );
  });

  it("escapes commas, quotes, and handles nullish cells per RFC-4180", () => {
    const csv = buildCsvContent(
      ["id", "note", "optional"],
      [{ id: 1, note: 'hello, "world"', optional: null }]
    );
    expect(csv).toBe('id,note,optional\n1,"hello, ""world""",');
  });
});
