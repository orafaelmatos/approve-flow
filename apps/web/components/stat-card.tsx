import { ArrowRight } from "lucide-react";

import { Card } from "@/components/ui/card";

export function StatCard({
  label,
  value,
  hint,
}: {
  label: string;
  value: string;
  hint: string;
}) {
  return (
    <Card className="flex min-h-36 flex-col justify-between">
      <div>
        <p className="text-xs uppercase tracking-[0.25em] text-muted-foreground">{label}</p>
        <p className="mt-4 text-3xl font-semibold">{value}</p>
      </div>
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <ArrowRight className="h-4 w-4" />
        <span>{hint}</span>
      </div>
    </Card>
  );
}

