import { AlertTriangle } from "lucide-react";
export function ErrorCard({ message }: { message: string }) { return <div className="flex gap-3 rounded-xl border border-destructive/40 bg-destructive/10 p-4 text-sm text-destructive"><AlertTriangle className="size-5 shrink-0" />{message}</div>; }
