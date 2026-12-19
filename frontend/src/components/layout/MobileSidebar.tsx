"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ShieldCheck } from "lucide-react";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import { Logo } from "@/components/shared/Logo";
import { NavIcon } from "@/components/layout/NavIcon";
import { NAV_ROUTES } from "@/config/navigation";
import { APP_CATEGORY, APP_NAME } from "@/lib/constants";
import { cn } from "@/lib/utils";

interface MobileSidebarProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onOpenCheckModal: () => void;
}

export function MobileSidebar({
  open,
  onOpenChange,
  onOpenCheckModal,
}: MobileSidebarProps) {
  const pathname = usePathname();

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="left" className="w-72 bg-[var(--surface)] p-0">
        <SheetHeader className="border-b border-border px-4 py-3.5 text-left">
          <Logo onClick={() => onOpenChange(false)} />
          <SheetTitle className="sr-only">{APP_NAME} Navigation</SheetTitle>
          <SheetDescription className="sr-only">
            {APP_CATEGORY}
          </SheetDescription>
        </SheetHeader>

        <nav className="flex-1 space-y-1 p-3" aria-label="Mobile Navigation">
          {NAV_ROUTES.map((route) => {
            const isActive =
              route.href === "/"
                ? pathname === "/"
                : pathname.startsWith(route.href);

            return (
              <Link
                key={route.href}
                href={route.href}
                onClick={() => onOpenChange(false)}
                aria-current={isActive ? "page" : undefined}
                className={cn(
                  "flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-[15px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                  isActive
                    ? "bg-[var(--accent-soft)] text-[var(--accent-deep)] font-semibold"
                    : "text-muted-foreground hover:bg-[var(--surface-2)] hover:text-foreground"
                )}
              >
                <NavIcon
                  name={route.icon}
                  aria-hidden="true"
                  className={cn(
                    "size-4 shrink-0",
                    isActive ? "text-primary" : "text-muted-foreground"
                  )}
                />
                <span className="truncate">{route.label}</span>
              </Link>
            );
          })}
        </nav>

        <Separator />
        <div className="p-4">
          <Button
            type="button"
            onClick={() => {
              onOpenChange(false);
              onOpenCheckModal();
            }}
            className="w-full rounded-full"
          >
            <ShieldCheck className="size-4" aria-hidden="true" />
            <span>Check a Payment</span>
          </Button>
        </div>
      </SheetContent>
    </Sheet>
  );
}
