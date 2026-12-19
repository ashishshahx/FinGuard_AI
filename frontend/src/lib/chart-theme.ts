import type { CSSProperties } from "react";

export const CHART_COLORS = {
  mint: "#5B53C8",
  teal: "#3C3489",
  sky: "#378ADD",
  fraud: "#9C36B5",
  warning: "#F6C85F",
  slate: "#A3A1B3",
  indigo: "#7F77DD",
  emerald: "#A6E3CD",
  rose: "#F3C1D3",
  grid: "rgba(15, 14, 22, 0.08)",
  axis: "#565466",
  legend: "#0F0E16",
} as const;

export const RECHARTS_TOOLTIP_STYLE: CSSProperties = {
  backgroundColor: "#0F0E16",
  border: "1px solid #3C3489",
  borderRadius: "10px",
  color: "#F2F1F7",
  fontSize: "13px",
  boxShadow: "rgba(0, 0, 0, 0.45) 0px 18px 40px -15px",
};

export const RECHARTS_TOOLTIP_ITEM_STYLE: CSSProperties = {
  color: "#F2F1F7",
};

export const RECHARTS_TOOLTIP_LABEL_STYLE: CSSProperties = {
  color: "#C9C4FF",
  fontWeight: 600,
  marginBottom: "2px",
};

export function formatNumber(
  value: number | null | undefined,
  decimals = 2
): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  if (Number.isInteger(value)) {
    return value.toLocaleString();
  }
  return value.toLocaleString(undefined, {
    minimumFractionDigits: 0,
    maximumFractionDigits: decimals,
  });
}

export function formatCellValue(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "number") {
    return Number.isInteger(value) ? value.toLocaleString() : value.toFixed(4);
  }
  return String(value);
}
