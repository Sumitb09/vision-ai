"use client";
import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { Navbar } from "@/components/layout/navbar";
export function AppShell({ children }: { children: React.ReactNode }) { const [open, setOpen] = useState(false); return <div className="min-h-screen"><Sidebar mobileOpen={open} onClose={() => setOpen(false)} /><div className="lg:pl-64"><Navbar onMenu={() => setOpen(true)} /><main className="mx-auto max-w-[1600px] p-4 lg:p-8">{children}</main></div></div>; }
