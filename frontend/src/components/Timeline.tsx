import { ArrowRight, History } from "lucide-react";
import type { StatusHistoryEntry } from "../types";
import { formatDateTime } from "../utils/format";
import { StatusBadge } from "./StatusBadge";

export function Timeline({ entries }: { entries: StatusHistoryEntry[] }) {
  if (entries.length === 0) {
    return (
      <p className="text-sm text-slate-400">
        No audit history recorded yet.
      </p>
    );
  }

  return (
    <ol className="relative space-y-6 border-l border-slate-800 pl-6">
      {entries.map((entry, idx) => (
        <li key={entry.id} className="relative">
          <span
            className={`absolute -left-[31px] flex h-4 w-4 items-center justify-center rounded-full border ${
              idx === entries.length - 1
                ? "border-sky-400 bg-sky-500/30"
                : "border-slate-600 bg-slate-900"
            }`}
          >
            <History className="h-2.5 w-2.5 text-sky-300" />
          </span>

          <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                {entry.from_status ? (
                  <>
                    <StatusBadge status={entry.from_status} />
                    <ArrowRight className="h-3.5 w-3.5 text-slate-500" />
                  </>
                ) : null}
                <StatusBadge status={entry.to_status} />
              </div>
              <time className="text-xs text-slate-400 tabular-nums">
                {formatDateTime(entry.created_at)}
              </time>
            </div>

            {entry.remarks ? (
              <p className="mt-2.5 text-sm leading-relaxed text-slate-200 whitespace-pre-wrap">
                {entry.remarks}
              </p>
            ) : null}

            <div className="mt-2 text-xs text-slate-400">
              Updated by{" "}
              <span className="font-medium text-slate-300">
                {entry.changed_by_name ?? `User #${entry.changed_by_id}`}
              </span>
              {entry.changed_by_role ? (
                <span className="ml-1.5 rounded bg-slate-800 px-1.5 py-0.5 text-[11px] uppercase tracking-wider text-slate-300">
                  {entry.changed_by_role}
                </span>
              ) : null}
            </div>
          </div>
        </li>
      ))}
    </ol>
  );
}
