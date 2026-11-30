import { AlertTriangle, CheckCircle2, Clock, Flame } from "lucide-react";
import type { ApplicationStatus } from "../types";

interface SlaBadgeProps {
  isOverdue: boolean;
  daysRemaining: number;
  status: ApplicationStatus;
  isUrgent?: boolean;
}

export function SlaBadge({
  isOverdue,
  daysRemaining,
  status,
  isUrgent,
}: SlaBadgeProps) {
  const isResolved =
    status === "approved" || status === "rejected" || status === "closed";

  if (isResolved) {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-xs font-medium text-emerald-300">
        <CheckCircle2 className="h-3.5 w-3.5" />
        SLA Closed
      </span>
    );
  }

  if (isOverdue) {
    const overdueDays = Math.abs(daysRemaining);
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-rose-500/40 bg-rose-500/15 px-2.5 py-0.5 text-xs font-semibold text-rose-300">
        <AlertTriangle className="h-3.5 w-3.5" />
        Overdue{overdueDays > 0 ? ` (${overdueDays}d)` : ""}
      </span>
    );
  }

  const urgentClass =
    daysRemaining <= 3 || isUrgent
      ? "border-amber-500/40 bg-amber-500/15 text-amber-300"
      : "border-slate-700 bg-slate-800/80 text-slate-300";

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium tabular-nums ${urgentClass}`}
    >
      {isUrgent ? (
        <Flame className="h-3.5 w-3.5 text-amber-400" />
      ) : (
        <Clock className="h-3.5 w-3.5" />
      )}
      {daysRemaining} {daysRemaining === 1 ? "day" : "days"} left
    </span>
  );
}
