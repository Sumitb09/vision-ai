"use client";
import { useEffect, useState } from "react";
export function ImagePreview({ file }: { file: File }) { const [url, setUrl] = useState(""); useEffect(() => { const next = URL.createObjectURL(file); setUrl(next); return () => URL.revokeObjectURL(next); }, [file]); return url ? <img src={url} alt={file.name} className="max-h-[440px] w-full rounded-xl object-contain" /> : null; }
