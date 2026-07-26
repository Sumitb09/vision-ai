"use client";
import { create } from "zustand";
import type { Activity } from "@/types/api";
interface HistoryState { activities: Activity[]; add: (activity: Activity) => void; }
export const useHistoryStore = create<HistoryState>((set) => ({ activities: [], add: (activity) => set((state) => ({ activities: [activity, ...state.activities].slice(0, 50) })) }));
