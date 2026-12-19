import { Suspense } from "react";
import { Loader2 } from "lucide-react";
import { PageHeader } from "@/components/shared/PageHeader";
import { PredictionWorkspace } from "@/components/prediction/PredictionWorkspace";

export default function FraudPredictionPage() {
  return (
    <div className="space-y-5">
      <PageHeader
        title="Check Fraud"
        description="Enter a single payment manually, upload a CSV spreadsheet, or pick a saved payment to check fraud risk."
        className="pb-4"
      />
      <Suspense
        fallback={
          <div className="flex h-52 items-center justify-center rounded-xl border border-border bg-card text-sm text-muted-foreground">
            <Loader2 className="mr-2 size-4 animate-spin text-primary" />
            Loading fraud check tools...
          </div>
        }
      >
        <PredictionWorkspace />
      </Suspense>
    </div>
  );
}
