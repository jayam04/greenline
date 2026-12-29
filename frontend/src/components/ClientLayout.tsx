"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Sidebar } from "@/components/Sidebar";
import { SidebarTrigger } from "@/components/hairline-sidebar";

export function ClientLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isPrint = pathname === "/cashflow/transactions/print";
  const isLogin = pathname === "/login";
  const isCashflowTransactions = pathname === "/cashflow/transactions";

  if (isPrint) {
    return <main className="print-layout">{children}</main>;
  }

  const content = (
    <div className={`flex min-h-0 min-w-0 w-full flex-1 flex-col ${isCashflowTransactions ? "lg:overflow-hidden" : ""}`}>
      {!isLogin && (
        <header className="sticky top-0 z-40 flex h-14 shrink-0 items-center justify-between border-b border-border bg-background px-4 lg:hidden">
          <Link href="/" className="rounded-[8px] bg-primary px-2.5 py-1 text-[15px] font-black lowercase tracking-[-0.025em] text-primary-foreground shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring">
            greenline
          </Link>
          <SidebarTrigger />
        </header>
      )}
      <main className={`min-w-0 w-full flex-1 px-4 pb-8 pt-4 md:px-8 ${isCashflowTransactions ? "lg:flex lg:h-full lg:min-h-0 lg:flex-col lg:overflow-hidden" : ""}`}>
        {children}
      </main>
    </div>
  );

  if (isLogin) {
    return <div className="min-h-dvh min-w-0">{content}</div>;
  }

  return (
    <Sidebar className={`min-h-dvh min-w-0 ${isCashflowTransactions ? "lg:h-dvh lg:overflow-hidden" : ""}`}>
      {content}
    </Sidebar>
  );
}
