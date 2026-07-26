import { cn } from "@/lib/utils";
export function Card({ className, children }: React.HTMLAttributes<HTMLDivElement>) { return <section className={cn("rounded-2xl border bg-card p-5 shadow-sm", className)}>{children}</section>; }
