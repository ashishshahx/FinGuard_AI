import { Suspense } from "react";
import { Loader2 } from "lucide-react";
import { PageHeader } from "@/components/shared/PageHeader";
import { EdaWorkspace } from "@/components/eda/EdaWorkspace";

export default function EdaAnalyticsPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        title="Payment Insights"
        description="See payment amounts, safe vs. risky ratios, and data completeness across your saved files."
      />
      <Suspense
        fallback={
          <div className="flex h-52 items-center justify-center rounded-xl border border-border bg-card text-sm text-muted-foreground">
            <Loader2 className="mr-2 size-4 animate-spin text-primary" />
            Loading payment insights...
          </div>
        }
      >
        <EdaWorkspace />
      </Suspense>
    </div>
  );
}
