"use client";

import React from "react";
import { usePathname } from "next/navigation";
import { Sidebar } from "@/components/Sidebar";

export function ClientLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isPrint = pathname === "/cashflow/transactions/print";
  const isLogin = pathname === "/login";
  const isCashflowTransactions = pathname === "/cashflow/transactions";

  if (isPrint) {
    return <main className="print-layout">{children}</main>;
  }

  return (
    <div className={`flex min-h-dvh min-w-0 flex-col lg:flex-row ${isCashflowTransactions ? "lg:h-dvh lg:min-h-0 lg:overflow-hidden" : ""}`}>
      {!isLogin && <Sidebar />}
      <div className={`flex min-h-0 min-w-0 w-full flex-1 flex-col ${!isLogin ? "lg:pl-64" : ""} ${isCashflowTransactions ? "lg:overflow-hidden" : ""}`}>
        <main className={`min-w-0 w-full flex-1 px-4 pb-8 pt-4 md:px-8 ${isCashflowTransactions ? "lg:flex lg:h-full lg:min-h-0 lg:flex-col lg:overflow-hidden" : ""}`}>
          {children}
        </main>
      </div>
    </div>
  );
}
