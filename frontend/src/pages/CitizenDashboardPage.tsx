import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  FilePlus2,
  FileText,
  RotateCcw,
  Search,
} from "lucide-react";
import { applicationsApi, departmentsApi, statsApi } from "../api/endpoints";
import { extractApiError } from "../api/client";
import { CitizenDashboardSkeleton } from "../components/Skeleton";
import { SlaBadge } from "../components/SlaBadge";
import { StatusBadge } from "../components/StatusBadge";
import type {
  Application,
  ApplicationStatus,
  Department,
  StatsSummary,
} from "../types";
import { formatDate, STATUS_LABELS } from "../utils/format";

const FILTERABLE_STATUSES: ApplicationStatus[] = [
  "submitted",
  "assigned",
  "under_review",
  "info_requested",
  "approved",
  "rejected",
  "closed",
];

export function CitizenDashboardPage() {
  const [stats, setStats] = useState<StatsSummary | null>(null);
  const [applications, setApplications] = useState<Application[]>([]);
  const [departments, setDepartments] = useState<Record<number, Department>>({});
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<ApplicationStatus | "">("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      setIsLoading(true);
      setError(null);
      try {
        const [summaryData, appsData, deptList] = await Promise.all([
          statsApi.summary(),
          applicationsApi.list({
            limit: 50,
            status: statusFilter,
            search,
          }),
          departmentsApi.list(),
        ]);

        if (!active) return;
        setStats(summaryData);
        setApplications(appsData.items);
        const deptMap: Record<number, Department> = {};
        for (const dept of deptList) {
          deptMap[dept.id] = dept;
        }
        setDepartments(deptMap);
      } catch (err) {
        if (active) {
          setError(extractApiError(err));
        }
      } finally {
        if (active) {
          setIsLoading(false);
        }
      }
    }

    const timer = window.setTimeout(loadDashboard, 200);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [search, statusFilter]);

  const inProgressCount = stats
    ? stats.submitted + stats.assigned + stats.under_review + stats.info_requested
    : 0;
  const resolvedCount = stats
    ? stats.approved + stats.rejected + stats.closed
    : 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            Citizen RTI Dashboard
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Track your filed Right to Information requests and statutory deadlines.
          </p>
        </div>

        <Link
          to="/citizen/new"
          className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
        >
          <FilePlus2 className="h-4 w-4" />
          File New RTI
        </Link>
      </div>

      {/* Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Total Filed
            </span>
            <FileText className="h-4 w-4 text-sky-400" />
          </div>
          <p className="mt-3 text-3xl font-bold text-white tabular-nums">
            {stats?.total ?? "—"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              In Progress
            </span>
            <Clock className="h-4 w-4 text-amber-400" />
          </div>
          <p className="mt-3 text-3xl font-bold text-white tabular-nums">
            {stats ? inProgressCount : "—"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Resolved
            </span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <p className="mt-3 text-3xl font-bold text-white tabular-nums">
            {stats ? resolvedCount : "—"}
          </p>
        </div>

        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-5">
          <div className="flex items-center justify-between text-rose-300/80">
            <span className="text-xs font-medium uppercase tracking-wider">
              Overdue
            </span>
            <AlertTriangle className="h-4 w-4 text-rose-400" />
          </div>
          <p className="mt-3 text-3xl font-bold text-rose-300 tabular-nums">
            {stats?.overdue ?? "—"}
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-800 bg-slate-900/50 p-4">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by reference number or title..."
            className="w-full rounded-lg border border-slate-700 bg-slate-950 py-2 pl-9 pr-3 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
          />
        </div>

        <select
          value={statusFilter}
          onChange={(e) =>
            setStatusFilter(e.target.value as ApplicationStatus | "")
          }
          className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
        >
          <option value="">All Statuses</option>
          {FILTERABLE_STATUSES.map((st) => (
            <option key={st} value={st}>
              {STATUS_LABELS[st]}
            </option>
          ))}
        </select>
      </div>

      {error ? (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      ) : null}

      {isLoading ? (
        <CitizenDashboardSkeleton />
      ) : applications.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-800 bg-slate-900/30 p-10 text-center">
          <p className="text-base font-medium text-slate-200">
            {search || statusFilter
              ? "No RTI applications match your filters"
              : "No RTI applications found"}
          </p>
          <p className="mt-1 text-sm text-slate-400">
            {search || statusFilter
              ? "Adjust your search terms or clear active filters to view all filed requests."
              : "Submit your first Right to Information request to get started."}
          </p>
          {search || statusFilter ? (
            <button
              type="button"
              onClick={() => {
                setSearch("");
                setStatusFilter("");
              }}
              className="mt-4 inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-sm font-medium text-slate-200 transition hover:bg-slate-700"
            >
              <RotateCcw className="h-4 w-4" />
              Clear Filters
            </button>
          ) : (
            <Link
              to="/citizen/new"
              className="mt-4 inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-sky-400"
            >
              <FilePlus2 className="h-4 w-4" />
              File New RTI
            </Link>
          )}
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {applications.map((app) => {
            const dept = departments[app.department_id];
            return (
              <Link
                key={app.id}
                to={`/applications/${app.id}`}
                className="group rounded-xl border border-slate-800 bg-slate-900/60 p-5 transition hover:border-sky-500/50 hover:bg-slate-900"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono text-xs font-semibold text-sky-400">
                    {app.reference_number}
                  </span>
                  <div className="flex items-center gap-2">
                    <StatusBadge status={app.status} />
                    <SlaBadge
                      isOverdue={app.is_overdue}
                      daysRemaining={app.days_remaining}
                      status={app.status}
                      isUrgent={app.is_urgent}
                    />
                  </div>
                </div>

                <h2 className="mt-3 text-base font-semibold text-white group-hover:text-sky-300">
                  {app.title}
                </h2>
                <p className="mt-1 line-clamp-2 text-sm text-slate-400">
                  {app.description}
                </p>

                <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/80 pt-3 text-xs text-slate-400">
                  <span>
                    {dept ? `${dept.code} — ${dept.name}` : `Dept #${app.department_id}`}
                  </span>
                  <span>Due {formatDate(app.due_date)}</span>
                </div>
              </Link>
            );
          })}
        </div>
      )}
    </div>
  );
}
