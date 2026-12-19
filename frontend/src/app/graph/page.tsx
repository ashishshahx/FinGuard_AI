import { Suspense } from "react";
import { Loader2 } from "lucide-react";
import { PageHeader } from "@/components/shared/PageHeader";
import { GraphWorkspace } from "@/components/graph/GraphWorkspace";

export default function GraphExplorerPage() {
  return (
    <div className="space-y-5">
      <PageHeader
        title="Payment Connections"
        description="Explore how payments are connected through shared cards and billing details to identify potentially suspicious activity."
        className="pb-4"
      />
      <Suspense
        fallback={
          <div className="flex h-52 items-center justify-center rounded-xl border border-border bg-card text-sm text-muted-foreground">
            <Loader2 className="mr-2 size-4 animate-spin text-primary" />
            Loading payment connections...
          </div>
        }
      >
        <GraphWorkspace />
      </Suspense>
    </div>
  );
}
