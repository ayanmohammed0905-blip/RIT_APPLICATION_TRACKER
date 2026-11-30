import type { ApplicationStatus } from "../types";
import { STATUS_LABELS } from "../utils/format";

const STATUS_STYLES: Record<ApplicationStatus, string> = {
  submitted: "bg-sky-500/15 text-sky-300 border-sky-500/30",
  assigned: "bg-indigo-500/15 text-indigo-300 border-indigo-500/30",
  under_review: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  info_requested: "bg-orange-500/15 text-orange-300 border-orange-500/30",
  in_progress: "bg-cyan-500/15 text-cyan-300 border-cyan-500/30",
  replied: "bg-teal-500/15 text-teal-300 border-teal-500/30",
  approved: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  rejected: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  transferred: "bg-purple-500/15 text-purple-300 border-purple-500/30",
  appealed: "bg-fuchsia-500/15 text-fuchsia-300 border-fuchsia-500/30",
  closed: "bg-slate-700/40 text-slate-300 border-slate-600/50",
};

export function StatusBadge({ status }: { status: ApplicationStatus | string }) {
  const style =
    STATUS_STYLES[status as ApplicationStatus] ??
    "bg-slate-800 text-slate-300 border-slate-700";
  const label = STATUS_LABELS[status as ApplicationStatus] ?? status;

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium tracking-wide ${style}`}
    >
      {label}
    </span>
  );
}
