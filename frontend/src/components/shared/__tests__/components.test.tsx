import { render } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ErrorBanner } from "@/components/shared/ErrorBanner";
import { KpiCard } from "@/components/shared/KpiCard";
import { SegmentedTabs } from "@/components/shared/SegmentedTabs";
import { StatusIndicator } from "@/components/shared/StatusIndicator";
import { PredictionResultCard } from "@/components/prediction/PredictionResultCard";

describe("Shared & Prediction UI components", () => {
  it("renders StatusIndicator states with accessible role=status", () => {
    const view = render(
      <StatusIndicator state="connected" label="API Connected" />
    );
    expect(view.getByRole("status")).toHaveTextContent("API Connected");

    view.rerender(<StatusIndicator state="disconnected" label="API Disconnected" />);
    expect(view.getByRole("status")).toHaveTextContent("API Disconnected");

    view.rerender(<StatusIndicator state="checking" />);
    expect(view.getByRole("status")).toHaveTextContent("Checking");
  });

  it("renders ErrorBanner and invokes retry callback", () => {
    const onRetry = vi.fn();
    const view = render(
      <ErrorBanner title="Load Error" message="Backend down." onRetry={onRetry} />
    );
    expect(view.getByRole("alert")).toHaveTextContent("Backend down.");
    view.getByRole("button", { name: /try again/i }).click();
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it("renders Fraud/High Risk and Explainability deep-link in PredictionResultCard", () => {
    const view = render(
      <PredictionResultCard
        canExplain
        result={{
          dataset: "processed.csv",
          transaction_id: 2987005,
          predicted_class: 1,
          prediction_label: "Fraud",
          fraud_probability: 0.7825,
          non_fraud_probability: 0.2175,
          actual_label: 1,
          sample_graph_size: 1200,
          classification_threshold: 0.5,
        }}
      />
    );
    expect(view.getByText("High Risk")).toBeInTheDocument();
    expect(view.getAllByText("78.25%").length).toBeGreaterThan(0);
    expect(view.getAllByText("0.50").length).toBeGreaterThan(0);
    const link = view.getByRole("link", { name: /see why it was flagged/i });
    expect(link).toHaveAttribute(
      "href",
      "/explainability?dataset=processed.csv&tx=2987005&sample_size=1200"
    );
    expect(
      view.getByRole("button", { name: /download json/i })
    ).toBeInTheDocument();
  });

  it("renders KpiCard and interactive SegmentedTabs", () => {
    const onChange = vi.fn();
    const view = render(
      <div>
        <KpiCard label="Total Nodes" value={250} subtext="Sampled" tone="mint" />
        <SegmentedTabs
          items={[
            { id: "a", label: "Tab A", count: 3 },
            { id: "b", label: "Tab B" },
          ]}
          value="a"
          onChange={onChange}
          ariaLabel="Sample tabs"
        />
      </div>
    );
    expect(view.getByText("Total Nodes")).toBeInTheDocument();
    expect(view.getByText("250")).toBeInTheDocument();
    view.getByRole("tab", { name: "Tab B" }).click();
    expect(onChange).toHaveBeenCalledWith("b");
  });
});
