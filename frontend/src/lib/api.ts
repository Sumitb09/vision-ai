import axios, { type AxiosError } from "axios";
import { useAuthStore } from "@/stores/auth-store";
import type { ApiError } from "@/types/api";

export const api = axios.create({ baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000", timeout: 60_000 });

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use((response) => response, (error: AxiosError<ApiError>) => {
  if (error.response?.status === 401) useAuthStore.getState().logout();
  return Promise.reject(error);
});

export const apiError = (error: unknown) => axios.isAxiosError<ApiError>(error) ? error.response?.data.detail ?? error.response?.data.message ?? "Request failed" : "Unexpected error";
