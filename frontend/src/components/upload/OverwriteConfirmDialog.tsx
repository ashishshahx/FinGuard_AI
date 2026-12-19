"use client";

import { AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

interface OverwriteConfirmDialogProps {
  open: boolean;
  targetName: "uploaded_data.csv" | "processed.csv";
  submitting?: boolean;
  onCancel: () => void;
  onConfirm: () => void;
}

export function OverwriteConfirmDialog({
  open,
  targetName,
  submitting = false,
  onCancel,
  onConfirm,
}: OverwriteConfirmDialogProps) {
  const isProcessed = targetName === "processed.csv";

  return (
    <Dialog open={open} onOpenChange={(nextOpen) => !nextOpen && onCancel()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <div className="mb-1 flex size-9 items-center justify-center rounded-lg border border-[var(--status-warning-border)] bg-[var(--status-warning-muted)] text-[var(--status-warning)]">
            <AlertTriangle className="size-4" aria-hidden="true" />
          </div>
          <DialogTitle>Replace Existing Dataset?</DialogTitle>
          <DialogDescription>
            {isProcessed
              ? "Replacing processed.csv updates the main dataset used across Data Insights, Fraud Check, Network Map, and Why Flagged. Your file must include TransactionID, isFraud, and the required payment columns. A safety backup (.bak) of the old file will be kept automatically."
              : "uploaded_data.csv already exists on the server. Confirming will back up the old file (.bak) and replace it with your new CSV."}
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button
            type="button"
            variant="outline"
            onClick={onCancel}
            disabled={submitting}
          >
            Cancel
          </Button>
          <Button
            type="button"
            onClick={onConfirm}
            disabled={submitting}
          >
            {submitting ? "Saving..." : `Confirm & Save ${targetName}`}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
