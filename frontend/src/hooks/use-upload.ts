"use client";
import { useState } from "react";
import { validateFile } from "@/lib/files";
export function useUpload(accepted: readonly string[]) { const [file, setFile] = useState<File | null>(null); const [error, setError] = useState<string | null>(null); const selectFile = (next: File) => { const validation = validateFile(next, accepted); if (validation) { setError(validation); return; } setError(null); setFile(next); }; return { file, error, selectFile, clear: () => setFile(null) }; }
