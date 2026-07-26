"use client";
import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";
import type { User } from "@/types/api";

interface AuthState { token: string | null; user: User | null; hydrated: boolean; login: (token: string, user: User) => void; logout: () => void; setHydrated: () => void; }
export const useAuthStore = create<AuthState>()(persist((set) => ({ token: null, user: null, hydrated: false, login: (token, user) => set({ token, user }), logout: () => set({ token: null, user: null }), setHydrated: () => set({ hydrated: true }) }), { name: "vision-ai-auth", storage: createJSONStorage(() => sessionStorage), onRehydrateStorage: () => (state) => state?.setHydrated() }));
