"use client";

import dynamic from "next/dynamic";
import { Loader2 } from "lucide-react";
import type { ForceGraphCanvasProps } from "@/components/graph/ForceGraphCanvasInner";

const ForceGraphCanvasInner = dynamic(
  () => import("@/components/graph/ForceGraphCanvasInner"),
  {
    ssr: false,
    loading: () => (
      <div className="flex h-[520px] w-full items-center justify-center rounded-[18px] border border-border bg-[var(--bg)] text-sm text-muted-foreground">
        <Loader2 className="mr-2 size-4 animate-spin text-primary" />
        Initializing interactive graph canvas...
      </div>
    ),
  }
);

export function ForceGraphCanvas(props: ForceGraphCanvasProps) {
  return <ForceGraphCanvasInner {...props} />;
}
