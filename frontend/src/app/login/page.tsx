"use client";

import React, { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth0 } from "@auth0/auth0-react";
import { setAuthToken } from "@/lib/api";
import { TrendingUp, Lock, User, ShieldCheck } from "lucide-react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function LoginPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading: isAuth0Loading, loginWithRedirect } = useAuth0();
  const auth0Enabled = process.env.NEXT_PUBLIC_AUTH0_ENABLED === "true";

  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin123");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    document.title = "Login · greenline";
  }, []);

  useEffect(() => {
    // If redirected to login due to an error/session expiration, show notice and do not auto-redirect
    const hasErrorParam = typeof window !== "undefined" && Boolean(window.location.search && window.location.search.includes("error="));
    if (hasErrorParam) {
      setError("Session unauthorized or expired. Please sign in again.");
      return;
    }
    if (isAuthenticated) {
      router.push("/");
    }
  }, [isAuthenticated, router]);

  const handleAuth0Login = async () => {
    setError("");
    setLoading(true);
    try {
      await loginWithRedirect();
    } catch (err: any) {
      setError(err?.message || "Failed to initiate Auth0 login");
      setLoading(false);
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const formData = new URLSearchParams();
      formData.append("username", username);
      formData.append("password", password);

      const res = await fetch(`${API_BASE}/api/v1/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData.toString(),
      });

      if (!res.ok) {
        throw new Error("Invalid username or password");
      }

      const data = await res.json();
      setAuthToken(data.access_token);
      router.push("/");
    } catch (err: any) {
      setError(err?.message || "Failed to log in");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-[85vh] flex items-center justify-center p-4 w-full">
      <div className="bg-white rounded-3xl border border-slate-200/80 p-8 md:p-10 max-w-md w-full shadow-[0_20px_50px_rgba(0,0,0,0.06)] relative">
        <div className="text-center mb-8">
          <div className="inline-flex p-3 bg-[#9FE837] text-[#0F172A] rounded-2xl shadow-[0_4px_16px_rgba(159,232,55,0.4)] mb-4">
            <TrendingUp className="w-8 h-8 stroke-[2.5]" />
          </div>
          <h1 className="text-2xl font-extrabold text-[#0F172A] tracking-tight">Welcome to Greenline</h1>
          <p className="text-xs font-semibold text-slate-500 mt-1">Sign in to your personal investment tracker</p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-rose-50 border border-rose-200 text-rose-600 text-xs font-bold rounded-2xl text-center">
            {error}
          </div>
        )}

        {auth0Enabled && (
          <>
            <div className="mb-6">
            <button
              type="button"
              onClick={handleAuth0Login}
              disabled={loading || isAuth0Loading}
              className="w-full py-3.5 bg-[#9FE837] hover:bg-[#8fd827] font-extrabold text-[#0F172A] text-xs uppercase tracking-wider rounded-full shadow-[0_4px_16px_rgba(159,232,55,0.4)] transition-all btn-press flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
            >
              <ShieldCheck className="w-4 h-4 stroke-[2.5]" />
              {isAuth0Loading ? "Connecting to Auth0..." : "Continue with Auth0"}
            </button>
            </div>

            <div className="relative my-6 text-center">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-slate-200"></div>
              </div>
              <div className="relative flex justify-center text-xs">
                <span className="bg-white px-2 font-semibold text-slate-400">or sign in with password</span>
              </div>
            </div>
          </>
        )}

        <form onSubmit={handleLogin} className="space-y-4 text-sm">
          <div>
            <label className="block text-xs font-bold text-slate-600 mb-1">Username</label>
            <div className="relative">
              <User className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                className="w-full bg-slate-50 border border-slate-200 text-slate-900 font-semibold rounded-2xl pl-10 pr-4 py-3 focus:outline-none focus:ring-2 focus:ring-[#9FE837]"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-600 mb-1">Password</label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-slate-50 border border-slate-200 text-slate-900 font-semibold rounded-2xl pl-10 pr-4 py-3 focus:outline-none focus:ring-2 focus:ring-[#9FE837]"
                required
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 bg-[#0F172A] hover:bg-slate-800 font-extrabold text-white text-xs uppercase tracking-wider rounded-full shadow-md transition-all btn-press mt-2 cursor-pointer disabled:opacity-50"
          >
            {loading ? "Signing in..." : "Sign In with Password"}
          </button>
        </form>

        <p className="text-center text-xs font-semibold text-slate-400 mt-6 pt-4 border-t border-slate-100">
          Default seed credentials: <code className="text-slate-700 font-mono bg-slate-100 px-1.5 py-0.5 rounded-md">admin</code> / <code className="text-slate-700 font-mono bg-slate-100 px-1.5 py-0.5 rounded-md">admin123</code>
        </p>
      </div>
    </div>
  );
}
