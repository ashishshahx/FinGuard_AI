"use client";

import { useCallback, useEffect, useState, type MouseEvent } from "react";
import Link from "next/link";
import { Menu, ShieldCheck } from "lucide-react";
import { usePathname } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Logo } from "@/components/shared/Logo";
import { NAV_ROUTES } from "@/config/navigation";
import { cn } from "@/lib/utils";

const HEADER_NAV_ITEMS = [
  { href: "/", sectionId: "hero", label: "Home" },
  { href: "/#tools", sectionId: "tools", label: "Explore Tools" },
  { href: "/#workflow", sectionId: "workflow", label: "How It Works" },
  { href: "/#about", sectionId: "about", label: "About" },
] as const;

const SECTION_IDS = ["tools", "workflow", "about"] as const;
const HEADER_OFFSET_PX = 88;

interface HeaderProps {
  onOpenMobileMenu: () => void;
  onOpenCheckModal: () => void;
}

export function Header({ onOpenMobileMenu, onOpenCheckModal }: HeaderProps) {
  const pathname = usePathname();
  const isHomePage = pathname === "/";
  const [activeHref, setActiveHref] = useState<string>("/");

  const updateActiveSection = useCallback(() => {
    if (!isHomePage) return;

    if (window.scrollY < 140) {
      setActiveHref("/");
      return;
    }

    const nearBottom =
      window.innerHeight + window.scrollY >=
      document.documentElement.scrollHeight - 40;
    if (nearBottom && document.getElementById("about")) {
      setActiveHref("/#about");
      return;
    }

    let current = "/";
    for (const id of SECTION_IDS) {
      const el = document.getElementById(id);
      if (!el) continue;
      if (el.getBoundingClientRect().top <= 160) {
        current = `/#${id}`;
      }
    }
    setActiveHref(current);
  }, [isHomePage]);

  useEffect(() => {
    if (!isHomePage) return;

    updateActiveSection();

    const observer = new IntersectionObserver(
      () => {
        updateActiveSection();
      },
      {
        rootMargin: "-96px 0px -45% 0px",
        threshold: [0, 0.15, 0.35, 0.6],
      }
    );

    for (const id of ["hero", ...SECTION_IDS]) {
      const el = document.getElementById(id);
      if (el) observer.observe(el);
    }

    let rafId = 0;
    const onScroll = () => {
      if (rafId) return;
      rafId = window.requestAnimationFrame(() => {
        rafId = 0;
        updateActiveSection();
      });
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      observer.disconnect();
      window.removeEventListener("scroll", onScroll);
      if (rafId) window.cancelAnimationFrame(rafId);
    };
  }, [isHomePage, updateActiveSection]);

  const handleHomeNavClick = (
    event: MouseEvent<HTMLAnchorElement>,
    href: string,
    sectionId: string
  ) => {
    if (!isHomePage) return;

    event.preventDefault();
    const prefersReducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)"
    ).matches;
    const behavior: ScrollBehavior = prefersReducedMotion ? "auto" : "smooth";

    if (href === "/") {
      setActiveHref("/");
      window.history.replaceState(null, "", "/");
      window.scrollTo({ top: 0, behavior });
      return;
    }

    const target = document.getElementById(sectionId);
    if (!target) return;

    setActiveHref(href);
    window.history.replaceState(null, "", `#${sectionId}`);
    const targetTop =
      target.getBoundingClientRect().top + window.scrollY - HEADER_OFFSET_PX;
    window.scrollTo({ top: Math.max(0, targetTop), behavior });
  };

  return (
    <header className="sticky top-0 z-30 border-b border-border/90 bg-[var(--surface)]/92 shadow-[0_4px_20px_-10px_rgba(60,52,137,0.16)] backdrop-blur-md">
      <div className="mx-auto flex h-[68px] max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        {/* Left: Mobile menu (homepage) + Brand + Nav */}
        <div className="flex min-w-0 items-center gap-4 sm:gap-8">
          <div className="flex items-center gap-2.5">
            <Button
              type="button"
              variant="outline"
              size="icon-sm"
              onClick={onOpenMobileMenu}
              aria-label="Open navigation menu"
              className="lg:hidden"
            >
              <Menu className="size-4" />
            </Button>
            <Logo />
          </div>

          {isHomePage ? (
            <nav
              className="hidden items-center gap-1.5 rounded-full border border-[var(--color-14)] bg-[var(--surface)] px-1.5 py-1 shadow-[0_2px_10px_-6px_rgba(60,52,137,0.18)] lg:flex"
              aria-label="Primary Navigation"
            >
              {HEADER_NAV_ITEMS.map((item) => {
                const active = activeHref === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={(e) =>
                      handleHomeNavClick(e, item.href, item.sectionId)
                    }
                    aria-current={active ? "page" : undefined}
                    className={cn(
                      "rounded-full px-4 py-1.5 text-[14px] font-semibold transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      active
                        ? "bg-[var(--accent-soft)] text-[var(--accent-deep)] shadow-[0_1px_3px_rgba(60,52,137,0.12)]"
                        : "text-foreground/75 hover:bg-[var(--accent-soft)]/55 hover:text-[var(--accent-deep)]"
                    )}
                  >
                    {item.label}
                  </Link>
                );
              })}
            </nav>
          ) : (
            <nav
              className="hidden items-center gap-1 rounded-full border border-[var(--color-14)] bg-[var(--surface)] px-1.5 py-1 shadow-[0_2px_10px_-6px_rgba(60,52,137,0.18)] lg:flex"
              aria-label="Primary Navigation"
            >
              {NAV_ROUTES.map((route) => {
                const active =
                  route.href === "/"
                    ? pathname === "/"
                    : pathname.startsWith(route.href);
                return (
                  <Link
                    key={route.href}
                    href={route.href}
                    aria-current={active ? "page" : undefined}
                    className={cn(
                      "rounded-full px-3.5 py-1.5 text-[13.5px] font-semibold transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      active
                        ? "bg-[var(--accent-soft)] text-[var(--accent-deep)] shadow-[0_1px_3px_rgba(60,52,137,0.12)]"
                        : "text-foreground/75 hover:bg-[var(--accent-soft)]/55 hover:text-[var(--accent-deep)]"
                    )}
                  >
                    {route.label}
                  </Link>
                );
              })}
            </nav>
          )}
        </div>

        {/* Right: Primary SaaS CTA */}
        <div className="flex shrink-0 items-center gap-2.5">
          <Button
            type="button"
            size="sm"
            onClick={onOpenCheckModal}
            className="h-10 rounded-full px-5 text-[14px] font-semibold shadow-[0_6px_16px_-6px_rgba(91,83,200,0.45)] transition-all duration-200 hover:-translate-y-px hover:shadow-[0_10px_20px_-6px_rgba(91,83,200,0.52)]"
          >
            <ShieldCheck className="size-4" strokeWidth={1.9} aria-hidden="true" />
            <span>Check a Payment</span>
          </Button>
        </div>
      </div>
    </header>
  );
}
