import { Suspense } from "react";
import { Loader2 } from "lucide-react";
import { PageHeader } from "@/components/shared/PageHeader";
import { ExplainabilityWorkspace } from "@/components/explainability/ExplainabilityWorkspace";

export default function ExplainabilityPage() {
  return (
    <div className="space-y-5">
      <PageHeader
        title="Why Was It Flagged?"
        description="Understand in simple terms why a payment was marked safe or suspicious, which details mattered most, and which payments are related."
        className="pb-4"
      />
      <Suspense
        fallback={
          <div className="flex h-52 items-center justify-center rounded-xl border border-border bg-card text-sm text-muted-foreground">
            <Loader2 className="mr-2 size-4 animate-spin text-primary" />
            Loading decision reasons...
          </div>
        }
      >
        <ExplainabilityWorkspace />
      </Suspense>
    </div>
  );
}
