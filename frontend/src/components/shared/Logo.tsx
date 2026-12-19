import Link from "next/link";
import { APP_NAME } from "@/lib/constants";
import { cn } from "@/lib/utils";

interface LogoProps {
  collapsed?: boolean;
  className?: string;
  onClick?: () => void;
}

export function Logo({ collapsed = false, className, onClick }: LogoProps) {
  return (
    <Link
      href="/"
      onClick={onClick}
      aria-label={`${APP_NAME} Home`}
      className={cn(
        "group flex items-center gap-2.5 rounded-lg py-1 text-foreground transition-opacity hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        collapsed && "justify-center px-0",
        className
      )}
    >
      <span className="flex size-9 shrink-0 items-center justify-center rounded-[11px] bg-gradient-to-br from-[var(--accent-strong)] to-[var(--accent-deep)] text-[var(--surface)] shadow-[0_6px_16px_-6px_rgba(91,83,200,0.55)] ring-1 ring-white/20 transition-transform duration-200 ease-[var(--ease-spring)] group-hover:scale-105">
        <svg
          viewBox="0 0 24 24"
          fill="none"
          className="size-[19px]"
          aria-hidden="true"
        >
          <path
            d="M12 2.75L4.75 5.9v5.35c0 4.65 3.05 8.88 7.25 10 4.2-1.12 7.25-5.35 7.25-10V5.9L12 2.75z"
            stroke="currentColor"
            strokeWidth="1.75"
            strokeLinejoin="round"
          />
          <path
            d="M8.5 10.25h7"
            stroke="currentColor"
            strokeWidth="1.6"
            strokeLinecap="round"
            opacity="0.7"
          />
          <path
            d="M9.25 13.75l1.9 1.9 3.6-3.8"
            stroke="currentColor"
            strokeWidth="1.9"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </span>
      {!collapsed && (
        <span className="truncate text-[18px] font-bold tracking-tight text-foreground">
          {APP_NAME}
        </span>
      )}
    </Link>
  );
}
