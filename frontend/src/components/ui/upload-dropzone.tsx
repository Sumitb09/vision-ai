"use client";
import { UploadCloud } from "lucide-react";
import { useDropzone } from "react-dropzone";
import { cn } from "@/lib/utils";
export function UploadDropzone({ onFile, accept, label, disabled }: { onFile: (file: File) => void; accept: Record<string, string[]>; label: string; disabled?: boolean }) { const { getRootProps, getInputProps, isDragActive } = useDropzone({ accept, multiple: false, disabled, onDrop: (files) => files[0] && onFile(files[0]) }); return <div {...getRootProps()} className={cn("cursor-pointer rounded-2xl border border-dashed p-10 text-center transition hover:border-primary hover:bg-muted/50", isDragActive && "border-primary bg-primary/5", disabled && "cursor-not-allowed opacity-50")}><input {...getInputProps()} /><UploadCloud className="mx-auto mb-3 size-8 text-primary" /><p className="font-medium">{isDragActive ? "Drop it here" : label}</p><p className="mt-1 text-sm text-muted-foreground">Drag and drop, or click to browse</p></div>; }
