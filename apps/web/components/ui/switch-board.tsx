import { cn } from "@/lib/utils";

export function SwitchBoard({ checked, label }: { checked: boolean; label: string }) {
  return (
    <div className="flex items-center gap-3">
      <span className={cn("h-3 w-3 rounded-full", checked ? "bg-success" : "bg-muted-foreground")} />
      <span className="text-sm text-muted-foreground">{label}</span>
    </div>
  );
}

