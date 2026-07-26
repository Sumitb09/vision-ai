"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { LoadingSpinner } from "@/components/ui/loading-spinner";
import { useAuthStore } from "@/stores/auth-store";
export function ProtectedRoute({ children }: { children: React.ReactNode }) { const { token, hydrated } = useAuthStore(); const router = useRouter(); useEffect(() => { if (hydrated && !token) router.replace("/login"); }, [hydrated, token, router]); if (!hydrated || !token) return <div className="grid min-h-screen place-items-center"><LoadingSpinner label="Loading workspace" /></div>; return <>{children}</>; }
