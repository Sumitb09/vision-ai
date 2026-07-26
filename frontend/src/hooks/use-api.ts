import { useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";
import type { MultimodalResponse } from "@/types/api";
export const useMultimodalUpload = (endpoint: string) => useMutation({ mutationFn: async (file: File) => { const form = new FormData(); form.append("file", file); return (await api.post<MultimodalResponse>(endpoint, form, { headers: { "Content-Type": "multipart/form-data" } })).data; } });
