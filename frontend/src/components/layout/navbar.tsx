"use client";
import { Bell, Menu, Search } from "lucide-react";
import { Input } from "@/components/ui/input";
import { ProfileDropdown } from "@/components/layout/profile-dropdown";
import { ThemeToggle } from "@/components/layout/theme-toggle";
export function Navbar({ onMenu }: { onMenu: () => void }) { return <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b bg-background/80 px-4 backdrop-blur-xl lg:px-8"><button className="lg:hidden" onClick={onMenu}><Menu className="size-5" /></button><div className="relative hidden max-w-md flex-1 md:block"><Search className="absolute left-3 top-3 size-4 text-muted-foreground" /><Input className="pl-9" placeholder="Search workspace..." /></div><div className="ml-auto flex items-center gap-1"><ThemeToggle /><button className="rounded-lg p-2 hover:bg-muted" aria-label="Notifications"><Bell className="size-4" /></button><ProfileDropdown /></div></header>; }
