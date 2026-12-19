import Link from "next/link";
import { Compass } from "lucide-react";
import { buttonVariants } from "@/components/ui/button";
import { EmptyState } from "@/components/shared/EmptyState";
import { cn } from "@/lib/utils";

export default function NotFound() {
  return (
    <EmptyState
      icon={Compass}
      title="Page Not Found"
      description="The page you requested does not exist in FinGuard AI."
    >
      <div className="flex justify-center">
        <Link href="/" className={cn(buttonVariants({ variant: "default" }))}>
          Back to Home
        </Link>
      </div>
    </EmptyState>
  );
}
