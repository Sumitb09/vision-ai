import { CheckCircle2 } from "lucide-react";
import { Card } from "@/components/ui/card";
export function ResponseCard({ title, children }: { title: string; children: React.ReactNode }) { return <Card><div className="mb-4 flex items-center gap-2 font-medium"><CheckCircle2 className="size-4 text-emerald-500" />{title}</div>{children}</Card>; }
