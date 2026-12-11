"use client";

import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth0 } from "@auth0/auth0-react";
import { removeAuthToken } from "@/lib/api";
import { useTheme } from "@/components/ThemeProvider";
import * as stylex from "@/lib/stylex";
import { sidebarStyles } from "@/styles/common";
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
import { MenuIcon } from "@/components/icons/menu";
import { XIcon } from "@/components/icons/x";

interface NavItem {
  href: string;
  label: string;
  icon: React.ElementType;
  count?: number;
}

interface NavGroup {
  label?: string;
  items: NavItem[];
}

const groups: NavGroup[] = [
  {
    items: [{ href: "/", label: "Home", icon: HomeIcon }],
  },
  {
    label: "Investing",
    items: [
      { href: "/investments", label: "Portfolio", icon: PieChartIcon },
      { href: "/investments/holdings", label: "Holdings", icon: BriefcaseIcon },
      { href: "/investments/transactions", label: "Trades", icon: ReceiptIcon },
      { href: "/investments/valuations", label: "Valuations", icon: ScaleIcon },
      { href: "/investments/discrepancies", label: "Reconcile", icon: AlertIcon },
    ],
  },
  {
    label: "Cashflow",
    items: [
      { href: "/cashflow", label: "Income & spend", icon: ArrowLeftRightIcon },
      { href: "/cashflow/transactions", label: "Transactions", icon: ListIcon },
      { href: "/cashflow/bank-transactions", label: "Bank transactions", icon: LandmarkIcon },
      { href: "/categories", label: "Categories", icon: TagsIcon },
    ],
  },
  {
    label: "Manage",
    items: [
      { href: "/accounts", label: "Accounts", icon: LandmarkIcon },
    ],
  },
];

function isActive(pathname: string, href: string): boolean {
  return pathname === href;
}

function getInitials(name?: string | null, email?: string | null): string {
  if (name && name.trim()) {
    const parts = name.trim().split(/\s+/);
    if (parts.length >= 2) {
      return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return name.slice(0, 2).toUpperCase();
  }
  if (email && email.trim()) {
    return email.slice(0, 2).toUpperCase();
  }
  return "GL";
}

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const { user, isAuthenticated, logout } = useAuth0();

  const [isMobileOpen, setIsMobileOpen] = useState(false);
  const [mounted, setMounted] = useState(false);
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);
  const drawerRef = useRef<HTMLElement>(null);
  const wasMobileOpen = useRef(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Close mobile sidebar on navigation.
  useEffect(() => {
    setIsMobileOpen(false);
  }, [pathname]);

  // Treat the mobile drawer as a modal: move focus inside, make page content inert,
  // and return focus to the trigger when the drawer closes.
  useEffect(() => {
    if (!isMobileOpen) {
      if (wasMobileOpen.current) {
        wasMobileOpen.current = false;
        menuButtonRef.current?.focus();
      }
      return;
    }

    wasMobileOpen.current = true;
    closeButtonRef.current?.focus();
    const pageMain = document.querySelector<HTMLElement>("main:not(.print-layout)");
    const wasInert = pageMain?.inert ?? false;
    if (pageMain) pageMain.inert = true;

    return () => {
      if (pageMain) pageMain.inert = wasInert;
    };
  }, [isMobileOpen]);

  const handleMobileDialogKeyDown = (event: React.KeyboardEvent<HTMLElement>) => {
    if (event.key === "Escape") {
      event.preventDefault();
      setIsMobileOpen(false);
      return;
    }
    if (event.key !== "Tab" || !drawerRef.current) return;

    const focusable = drawerRef.current.querySelectorAll<HTMLElement>(
      'a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])'
    );
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (!first || !last) {
      event.preventDefault();
    } else if (event.shiftKey && (document.activeElement === first || !drawerRef.current.contains(document.activeElement))) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && (document.activeElement === last || !drawerRef.current.contains(document.activeElement))) {
      event.preventDefault();
      first.focus();
    }
  };

  const handleLogout = () => {
    removeAuthToken();
    if (isAuthenticated) {
      logout({
        logoutParams: {
          returnTo: typeof window !== "undefined" ? window.location.origin : undefined,
        },
      });
    } else {
      router.push("/login");
    }
  };

  const displayName = (isAuthenticated && user?.name) ? user.name : (user?.email || "Admin");
  const displayEmail = (isAuthenticated && user?.email) ? user.email : "admin@greenline.local";
  const initials = getInitials(user?.name, user?.email);

  const sidebarBody = (onNavigate?: () => void) => (
    <div {...stylex.props(sidebarStyles.sidebarContainer)}>
      {/* Brand Header */}
      <div {...stylex.props(sidebarStyles.brandHeader)}>
        <Link
          href="/"
          onClick={onNavigate}
          className="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-surface"
          {...stylex.props(sidebarStyles.brandBadge)}
        >
          greenline
        </Link>
      </div>

      {/* Navigation Groups */}
      <nav {...stylex.props(sidebarStyles.navContainer)} aria-label="Main Navigation">
        {groups.map((group, groupIndex) => (
          <div key={groupIndex} {...stylex.props(sidebarStyles.groupWrapper)}>
            {group.label && (
              <div {...stylex.props(sidebarStyles.groupHeader)}>
                {group.label}
              </div>
            )}
            <div className="space-y-0.5">
              {group.items.map((item) => {
                const active = isActive(pathname, item.href);
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    onClick={onNavigate}
                    aria-current={active ? "page" : undefined}
                    className="hover:bg-surface-2 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-surface"
                    {...stylex.props(sidebarStyles.navItem, active && sidebarStyles.navItemActive)}
                  >
                    <Icon size={16} active={active} className="shrink-0" />
                    <span className="flex-1">{item.label}</span>
                    {item.count !== undefined && (
                      <span {...stylex.props(sidebarStyles.countBadge)}>
                        {item.count}
                      </span>
                    )}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* User Profile & Theme Controls */}
      <div {...stylex.props(sidebarStyles.userProfileSection)}>
        <div className="flex items-center gap-3 px-1">
          {isAuthenticated && user?.picture ? (
            /* eslint-disable-next-line @next/next/no-img-element */
            <img
              src={user.picture}
              alt={displayName}
              className="w-8 h-8 rounded-full object-cover border border-border shrink-0"
            />
          ) : (
            <div {...stylex.props(sidebarStyles.userAvatar)}>
              {initials}
            </div>
          )}
          <div className="min-w-0 flex-1">
            <div className="truncate text-xs font-semibold text-foreground">
              {displayName}
            </div>
            <div className="truncate text-[10px] text-muted">
              {displayEmail}
            </div>
          </div>
          <Link
            href="/settings"
            onClick={onNavigate}
            aria-label="Settings"
            title="Settings"
            className="shrink-0 rounded-control p-1.5 text-subtle transition-colors hover:bg-surface-2 hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            <SettingsIcon size={16} />
          </Link>
        </div>

        {/* Sleeker theme mode toggle & red logout button in same row */}
        <div className="mt-2.5 flex items-center justify-between gap-2 px-1">
          <div {...stylex.props(sidebarStyles.themeToggleWrapper)} role="group" aria-label="Theme mode">
            <button
              aria-label="Light mode"
              title="Light mode"
              onClick={() => setTheme("light")}
              {...stylex.props(
                sidebarStyles.themeToggleButton,
                mounted && theme === "light" && sidebarStyles.themeToggleButtonActive
              )}
            >
              <SunIcon size={14} />
            </button>
            <button
              aria-label="Dark mode"
              title="Dark mode"
              onClick={() => setTheme("dark")}
              {...stylex.props(
                sidebarStyles.themeToggleButton,
                mounted && theme === "dark" && sidebarStyles.themeToggleButtonActive
              )}
            >
              <MoonIcon size={14} />
            </button>
            <button
              aria-label="System mode"
              title="System mode"
              onClick={() => setTheme("system")}
              {...stylex.props(
                sidebarStyles.themeToggleButton,
                mounted && theme === "system" && sidebarStyles.themeToggleButtonActive
              )}
            >
              <LaptopIcon size={14} />
            </button>
          </div>

          <button
            onClick={handleLogout}
            aria-label="Log out"
            title="Log out"
            className="text-loss hover:bg-loss-soft focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            {...stylex.props(sidebarStyles.logoutButton)}
          >
            <LogOutIcon size={14} />
            <span>Log out</span>
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <>
      {/* Mobile Top Header */}
      <div className="flex lg:!hidden items-center justify-between" {...stylex.props(sidebarStyles.mobileHeader)}>
        <Link href="/" className="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-surface" {...stylex.props(sidebarStyles.brandBadge)}>
          greenline
        </Link>
        <button
          ref={menuButtonRef}
          onClick={() => setIsMobileOpen(true)}
          aria-label="Open navigation menu"
          aria-haspopup="dialog"
          aria-expanded={isMobileOpen}
          aria-controls="mobile-navigation-dialog"
          className="-mr-2 rounded-control p-2 text-muted hover:bg-surface-2 hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        >
          <MenuIcon size={20} />
        </button>
      </div>

      {/* Mobile Sidebar Overlay Drawer */}
      {isMobileOpen && (
        <div className="fixed inset-0 z-[60] lg:hidden flex">
          <div
            aria-hidden="true"
            data-testid="sidebar-backdrop"
            className="fixed inset-0 bg-black/50 transition-opacity motion-reduce:transition-none"
            onClick={() => setIsMobileOpen(false)}
          />
          <aside
            ref={drawerRef}
            id="mobile-navigation-dialog"
            role="dialog"
            aria-modal="true"
            aria-label="Navigation menu"
            onKeyDown={handleMobileDialogKeyDown}
            className="relative z-10 flex h-full w-72 max-w-[calc(100%-3rem)] flex-col shadow-2xl"
          >
            <button
              ref={closeButtonRef}
              onClick={() => setIsMobileOpen(false)}
              aria-label="Close navigation menu"
              className="absolute right-3 top-3 z-10 rounded-control p-2 text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              <XIcon size={24} />
            </button>
            {sidebarBody(() => setIsMobileOpen(false))}
          </aside>
        </div>
      )}

      {/* Desktop Sidebar (Fixed Left) */}
      <aside className="hidden lg:flex w-64 flex-col fixed inset-y-0 z-50">
        {sidebarBody()}
      </aside>
    </>
  );
}
