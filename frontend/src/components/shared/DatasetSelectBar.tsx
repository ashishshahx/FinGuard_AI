"use client";

import Link from "next/link";
import { Database } from "lucide-react";
import { EmptyState } from "@/components/shared/EmptyState";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import type { DatasetItem } from "@/types/api";

interface DatasetSelectProps {
  datasets: DatasetItem[];
  value: string;
  onChange: (dataset: string) => void;
  disabled?: boolean;
  label?: string;
  id?: string;
}

export function DatasetSelect({
  datasets,
  value,
  onChange,
  disabled = false,
  label = "Choose Dataset File",
  id = "dataset-selector",
}: DatasetSelectProps) {
  const available = datasets.filter((d) => d.available);

  return (
    <div className="space-y-1.5">
      <label
        htmlFor={id}
        className="block text-[13px] font-medium text-muted-foreground"
      >
        {label}
      </label>
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled || available.length === 0}
        className="fg-select"
      >
        {available.length === 0 ? (
          <option value="">No datasets available</option>
        ) : (
          available.map((item) => (
            <option key={item.name} value={item.name}>
              {item.name} ({item.size_mb.toFixed(1)} MB)
            </option>
          ))
        )}
      </select>
    </div>
  );
}

export function NoDatasetEmptyState({
  title = "No Data Uploaded Yet",
  description = "Please upload or save a transaction CSV file on the Upload Data page before viewing insights or running fraud checks.",
}: {
  title?: string;
  description?: string;
}) {
  return (
    <EmptyState icon={Database} title={title} description={description}>
      <div className="flex flex-wrap justify-center gap-3">
        <Link href="/upload" className={cn(buttonVariants())}>
          Go to Upload Data
        </Link>
        <Link href="/" className={cn(buttonVariants({ variant: "outline" }))}>
          Back to Home
        </Link>
      </div>
    </EmptyState>
  );
}
