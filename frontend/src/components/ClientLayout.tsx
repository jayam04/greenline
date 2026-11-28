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
    <div className={`min-h-dvh flex flex-col lg:flex-row ${isCashflowTransactions ? "lg:h-dvh lg:min-h-0 lg:overflow-hidden" : ""}`}>
      {!isLogin && <Sidebar />}
      <div className={`flex-1 flex flex-col w-full ${!isLogin ? "lg:pl-64" : ""} ${isCashflowTransactions ? "lg:min-h-0" : ""}`}>
        <main className={`flex-1 w-full px-4 md:px-8 pb-8 pt-4 ${isCashflowTransactions ? "lg:min-h-0 lg:overflow-hidden" : ""}`}>
          {children}
        </main>
      </div>
    </div>
  );
}
