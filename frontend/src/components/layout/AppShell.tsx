"use client";

import { useState, type ReactNode } from "react";
import { usePathname } from "next/navigation";
import { MotionConfig, motion } from "framer-motion";
import { BackendStatusProvider } from "@/hooks/useBackendStatus";
import { MobileSidebar } from "@/components/layout/MobileSidebar";
import { Header } from "@/components/layout/Header";
import { CheckFraudModal } from "@/components/shared/CheckFraudModal";

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [checkModalOpen, setCheckModalOpen] = useState(false);

  return (
    <MotionConfig reducedMotion="user">
      <BackendStatusProvider>
        <div className="flex min-h-screen w-full flex-col bg-transparent text-foreground">
          <a
            href="#main-content"
            className="sr-only focus:not-sr-only focus:fixed focus:top-3 focus:left-3 focus:z-50 focus:rounded-lg focus:bg-primary focus:px-3 focus:py-2 focus:text-sm focus:font-semibold focus:text-primary-foreground"
          >
            Skip to main content
          </a>

          <Header
            onOpenMobileMenu={() => setMobileMenuOpen(true)}
            onOpenCheckModal={() => setCheckModalOpen(true)}
          />

          <MobileSidebar
            open={mobileMenuOpen}
            onOpenChange={setMobileMenuOpen}
            onOpenCheckModal={() => setCheckModalOpen(true)}
          />

          <main
            id="main-content"
            className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:px-8 lg:py-8"
          >
            <motion.div
              key={pathname}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.18, ease: "easeOut" }}
            >
              {children}
            </motion.div>
          </main>

          <CheckFraudModal
            open={checkModalOpen}
            onOpenChange={setCheckModalOpen}
          />
        </div>
      </BackendStatusProvider>
    </MotionConfig>
  );
}
