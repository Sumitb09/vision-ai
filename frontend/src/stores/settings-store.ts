"use client";
import { create } from "zustand";
import { persist } from "zustand/middleware";
interface SettingsState { apiUrl: string; setApiUrl: (apiUrl: string) => void; }
export const useSettingsStore = create<SettingsState>()(persist((set) => ({ apiUrl: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000", setApiUrl: (apiUrl) => set({ apiUrl }) }), { name: "vision-ai-settings" }));
