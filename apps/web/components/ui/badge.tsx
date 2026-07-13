import type { HTMLAttributes } from "react";

import { cn } from "@/lib/utils";

const toneStyles = {
  neutral: "bg-slate-100 text-slate-700",
  warning: "bg-amber-100 text-amber-800",
  success: "bg-emerald-100 text-emerald-800",
  danger: "bg-rose-100 text-rose-800",
  info: "bg-sky-100 text-sky-800",
};

export function Badge({
  className,
  tone = "neutral",
  ...props
}: HTMLAttributes<HTMLSpanElement> & { tone?: keyof typeof toneStyles }) {
  return <span className={cn("inline-flex rounded-full px-3 py-1 text-xs font-semibold", toneStyles[tone], className)} {...props} />;
}

