"use client";

import React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth0 } from "@auth0/auth0-react";
import { Sidebar as HairlineSidebar, type SidebarSection } from "@/components/hairline-sidebar";
import { removeAuthToken } from "@/lib/api";
import { useTheme } from "@/components/ThemeProvider";
import { HomeIcon } from "@/components/icons/home";
import { PieChartIcon } from "@/components/icons/pie-chart";
import { BriefcaseIcon } from "@/components/icons/briefcase";
import { ReceiptIcon } from "@/components/icons/receipt";
import { ScaleIcon } from "@/components/icons/scale";
import { AlertIcon } from "@/components/icons/alert";
import { ArrowLeftRightIcon } from "@/components/icons/arrow-left-right";
import { ListIcon } from "@/components/icons/list";
import { TagsIcon } from "@/components/icons/tags";
import { LandmarkIcon } from "@/components/icons/landmark";
import { SettingsIcon } from "@/components/icons/settings";
import { LogOutIcon } from "@/components/icons/log-out";
import { SunIcon } from "@/components/icons/sun";
import { MoonIcon } from "@/components/icons/moon";
import { LaptopIcon } from "@/components/icons/laptop";

const sections: SidebarSection[] = [
  { id: "home", items: [{ id: "/", label: "Home", href: "/", icon: HomeIcon }] },
  {
    id: "investing",
    label: "Investing",
    items: [
      { id: "/investments", label: "Portfolio", href: "/investments", icon: PieChartIcon },
      { id: "/investments/holdings", label: "Holdings", href: "/investments/holdings", icon: BriefcaseIcon },
      { id: "/investments/transactions", label: "Trades", href: "/investments/transactions", icon: ReceiptIcon },
      { id: "/investments/valuations", label: "Valuations", href: "/investments/valuations", icon: ScaleIcon },
      { id: "/investments/discrepancies", label: "Reconcile", href: "/investments/discrepancies", icon: AlertIcon },
    ],
  },
  {
    id: "cashflow",
    label: "Cashflow",
    items: [
      { id: "/cashflow", label: "Income & spend", href: "/cashflow", icon: ArrowLeftRightIcon },
      { id: "/cashflow/transactions", label: "Transactions", href: "/cashflow/transactions", icon: ListIcon },
      { id: "/cashflow/bank-transactions", label: "Bank transactions", href: "/cashflow/bank-transactions", icon: LandmarkIcon },
      { id: "/categories", label: "Categories", href: "/categories", icon: TagsIcon },
    ],
  },
  { id: "manage", label: "Manage", items: [{ id: "/accounts", label: "Accounts", href: "/accounts", icon: LandmarkIcon }] },
];

export function Sidebar({ children, className = "" }: { children?: React.ReactNode; className?: string }) {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const { user, isAuthenticated, logout } = useAuth0();
  const displayName = isAuthenticated && user?.name ? user.name : user?.email || "Admin";
  const displayEmail = isAuthenticated && user?.email ? user.email : "admin@greenline.local";

  const handleLogout = () => {
    removeAuthToken();
    if (isAuthenticated) {
      logout({ logoutParams: { returnTo: typeof window !== "undefined" ? window.location.origin : undefined } });
    } else {
      router.push("/login");
    }
  };

  return (
    <HairlineSidebar
      sections={sections}
      footer={[{ id: "/settings", label: "Settings", href: "/settings", icon: SettingsIcon }]}
      value={pathname}
      width={256}
      collapsed={false}
      resizable={false}
      shortcut={false}
      label="Main"
      linkAs={Link}
      className={className}
      header={
        <Link
          href="/"
          className="inline-flex rounded-[8px] bg-primary px-2.5 py-1 text-[15px] font-black lowercase tracking-[-0.025em] text-primary-foreground shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        >
          greenline
        </Link>
      }
      user={{ name: displayName, detail: displayEmail, avatar: isAuthenticated ? user?.picture : undefined }}
      userMenu={[
        { type: "label", label: "Appearance" },
        { type: "checkbox", id: "theme-light", label: "Light mode", icon: <SunIcon size={16} />, checked: theme === "light", onCheckedChange: (checked) => checked && setTheme("light") },
        { type: "checkbox", id: "theme-dark", label: "Dark mode", icon: <MoonIcon size={16} />, checked: theme === "dark", onCheckedChange: (checked) => checked && setTheme("dark") },
        { type: "checkbox", id: "theme-system", label: "System mode", icon: <LaptopIcon size={16} />, checked: theme === "system", onCheckedChange: (checked) => checked && setTheme("system") },
        { type: "separator" },
        { id: "logout", label: "Log out", icon: <LogOutIcon size={16} />, destructive: true, onSelect: handleLogout },
      ]}
    >
      {children}
    </HairlineSidebar>
  );
}
