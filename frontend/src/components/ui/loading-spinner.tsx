import { LoaderCircle } from "lucide-react";
export function LoadingSpinner({ label = "Processing" }: { label?: string }) { return <div className="flex items-center gap-2 text-sm text-muted-foreground"><LoaderCircle className="size-4 animate-spin" />{label}</div>; }
