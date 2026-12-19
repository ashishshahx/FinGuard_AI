export type NavIconKey =
  | "overview"
  | "upload"
  | "eda"
  | "prediction"
  | "graph"
  | "explainability";

export interface NavRouteItem {
  href: string;
  label: string;
  title: string;
  description: string;
  icon: NavIconKey;
  phase: string;
}

export const NAV_ROUTES: NavRouteItem[] = [
  {
    href: "/",
    label: "Home",
    title: "FinGuard AI",
    description:
      "Simple AI-powered fraud detection for single payments and CSV spreadsheets.",
    icon: "overview",
    phase: "Home",
  },
  {
    href: "/prediction",
    label: "Check Fraud",
    title: "Check Fraud",
    description:
      "Enter a payment manually or upload a CSV file to check fraud risk.",
    icon: "prediction",
    phase: "Check",
  },
  {
    href: "/upload",
    label: "Upload Data",
    title: "Upload Data",
    description:
      "Upload a CSV spreadsheet, preview records, and save it to your workspace.",
    icon: "upload",
    phase: "Upload",
  },
  {
    href: "/eda",
    label: "Insights",
    title: "Payment Insights",
    description:
      "View payment amounts, safe vs. risky ratios, and data completeness.",
    icon: "eda",
    phase: "Insights",
  },
  {
    href: "/graph",
    label: "Connections",
    title: "Payment Connections",
    description:
      "Discover how payments connect through shared cards or billing areas.",
    icon: "graph",
    phase: "Connections",
  },
  {
    href: "/explainability",
    label: "Why Flagged",
    title: "Why Was It Flagged?",
    description:
      "Understand the key payment clues and linked transactions behind a decision.",
    icon: "explainability",
    phase: "Reasons",
  },
];
