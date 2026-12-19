"use client";

import { useRouter } from "next/navigation";
import { ArrowRight, CreditCard, FileUp, FolderCheck } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

interface CheckFraudModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function CheckFraudModal({ open, onOpenChange }: CheckFraudModalProps) {
  const router = useRouter();

  const navigateTo = (href: string) => {
    onOpenChange(false);
    router.push(href);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="rounded-[24px] border border-[var(--color-14)] bg-[var(--surface)] p-6 shadow-[0_24px_64px_-24px_rgba(60,52,137,0.32)] sm:max-w-[660px] sm:p-8">
        <DialogHeader className="space-y-2 pr-8 text-left">
          <DialogTitle className="text-[22px] leading-snug font-bold tracking-tight text-foreground">
            How would you like to check for fraud?
          </DialogTitle>
          <DialogDescription className="text-[15px] leading-[23px] font-normal text-muted-foreground">
            Choose whether you want to enter a single payment manually or upload
            a CSV file to check multiple payments at once.
          </DialogDescription>
        </DialogHeader>

        <div className="mt-3 grid gap-5 sm:grid-cols-2">
          <button
            type="button"
            onClick={() => navigateTo("/prediction?mode=manual")}
            className="group flex h-full flex-col justify-between rounded-[18px] border border-border bg-[var(--surface)] p-5 text-left shadow-[0_4px_18px_-14px_rgba(60,52,137,0.16)] transition-all duration-200 hover:-translate-y-0.5 hover:border-[var(--accent-strong)]/75 hover:shadow-[0_14px_28px_-18px_rgba(91,83,200,0.28)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            <div>
              <span className="inline-flex size-11 items-center justify-center rounded-[13px] border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)] transition-colors duration-200 group-hover:border-[var(--accent-strong)] group-hover:bg-[var(--accent-strong)] group-hover:text-[var(--surface)]">
                <CreditCard
                  className="size-5"
                  strokeWidth={1.75}
                  aria-hidden="true"
                />
              </span>
              <h3 className="mt-4 text-[17px] leading-snug font-semibold text-foreground transition-colors group-hover:text-[var(--accent-deep)]">
                Enter Details Manually
              </h3>
              <p className="mt-2 text-[14px] leading-[21px] font-normal text-muted-foreground">
                Enter payment details to check whether a transaction looks safe
                or potentially suspicious.
              </p>
            </div>
            <span className="mt-5 inline-flex items-center gap-1.5 text-[14px] font-semibold text-[var(--accent-strong)] transition-colors group-hover:text-[var(--accent-deep)]">
              <span>Start Manual Check</span>
              <ArrowRight
                className="size-4 transition-transform duration-200 group-hover:translate-x-0.5"
                strokeWidth={1.9}
                aria-hidden="true"
              />
            </span>
          </button>

          <button
            type="button"
            onClick={() => navigateTo("/prediction?mode=upload")}
            className="group flex h-full flex-col justify-between rounded-[18px] border border-border bg-[var(--surface)] p-5 text-left shadow-[0_4px_18px_-14px_rgba(60,52,137,0.16)] transition-all duration-200 hover:-translate-y-0.5 hover:border-[var(--accent-strong)]/75 hover:shadow-[0_14px_28px_-18px_rgba(91,83,200,0.28)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            <div>
              <span className="inline-flex size-11 items-center justify-center rounded-[13px] border border-[var(--color-9)]/50 bg-[var(--accent-soft)] text-[var(--accent-deep)] transition-colors duration-200 group-hover:border-[var(--accent-strong)] group-hover:bg-[var(--accent-strong)] group-hover:text-[var(--surface)]">
                <FileUp
                  className="size-5"
                  strokeWidth={1.75}
                  aria-hidden="true"
                />
              </span>
              <h3 className="mt-4 text-[17px] leading-snug font-semibold text-foreground transition-colors group-hover:text-[var(--accent-deep)]">
                Upload a CSV File
              </h3>
              <p className="mt-2 text-[14px] leading-[21px] font-normal text-muted-foreground">
                Upload your transaction file to review multiple payments and
                download the results.
              </p>
            </div>
            <span className="mt-5 inline-flex items-center gap-1.5 text-[14px] font-semibold text-[var(--accent-strong)] transition-colors group-hover:text-[var(--accent-deep)]">
              <span>Upload &amp; Check CSV</span>
              <ArrowRight
                className="size-4 transition-transform duration-200 group-hover:translate-x-0.5"
                strokeWidth={1.9}
                aria-hidden="true"
              />
            </span>
          </button>
        </div>

        <div className="mt-1 flex flex-wrap items-center justify-between gap-2 rounded-[14px] border border-border bg-[var(--accent-soft)]/35 px-4 py-3 text-[14px]">
          <span className="inline-flex items-center gap-2 font-medium text-muted-foreground">
            <FolderCheck
              className="size-4 text-[var(--accent-strong)]"
              strokeWidth={1.75}
              aria-hidden="true"
            />
            <span>Already uploaded a file?</span>
          </span>
          <button
            type="button"
            onClick={() => navigateTo("/prediction?mode=saved")}
            className="inline-flex items-center gap-1 font-semibold text-[var(--accent-strong)] transition-colors hover:text-[var(--accent-deep)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            <span>View Saved File</span>
            <ArrowRight className="size-3.5" strokeWidth={2} aria-hidden="true" />
          </button>
        </div>
      </DialogContent>
    </Dialog>
  );
}
