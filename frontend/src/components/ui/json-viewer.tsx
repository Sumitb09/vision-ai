"use client";
import { Copy } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
export function JSONViewer({ value }: { value: unknown }) { const content = JSON.stringify(value, null, 2); return <div className="relative"><Button className="absolute right-2 top-2" size="sm" variant="ghost" onClick={() => { navigator.clipboard.writeText(content); toast.success("JSON copied"); }}><Copy className="size-3" />Copy JSON</Button><pre className="max-h-96 overflow-auto rounded-xl bg-muted p-4 pt-12 text-xs leading-6">{content}</pre></div>; }
