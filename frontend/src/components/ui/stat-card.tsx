import { type LucideIcon } from "lucide-react";
import { Card } from "@/components/ui/card";
export function StatCard({ icon: Icon, label, value, trend }: { icon: LucideIcon; label: string; value: string; trend: string }) { return <Card className="relative overflow-hidden"><Icon className="absolute right-4 top-4 size-5 text-primary" /><p className="text-sm text-muted-foreground">{label}</p><p className="mt-2 text-3xl font-semibold">{value}</p><p className="mt-2 text-xs text-emerald-500">{trend}</p></Card>; }
