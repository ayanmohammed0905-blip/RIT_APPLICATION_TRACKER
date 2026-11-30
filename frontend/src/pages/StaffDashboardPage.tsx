import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  FileSearch,
  Flame,
  Inbox,
  RotateCcw,
  Search,
} from "lucide-react";
import { applicationsApi, departmentsApi, statsApi } from "../api/endpoints";
import { extractApiError } from "../api/client";
import { StaffQueueSkeleton } from "../components/Skeleton";
import { SlaBadge } from "../components/SlaBadge";
import { StatusBadge } from "../components/StatusBadge";
import { useAuth } from "../context/AuthContext";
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

export function StaffDashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState<StatsSummary | null>(null);
  const [applications, setApplications] = useState<Application[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [deptMap, setDeptMap] = useState<Record<number, Department>>({});

  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState<ApplicationStatus | "">("");
  const [departmentFilter, setDepartmentFilter] = useState<number | "">("");
  const [overdueOnly, setOverdueOnly] = useState(false);

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function loadQueue() {
      setIsLoading(true);
      setError(null);
      try {
        const [summaryData, appsData, deptList] = await Promise.all([
          statsApi.summary(),
          applicationsApi.list({
            limit: 50,
            status: statusFilter,
            department_id: departmentFilter,
            search,
            overdue_only: overdueOnly,
          }),
          departmentsApi.list(),
        ]);

        if (!active) return;
        setStats(summaryData);
        setApplications(appsData.items);
        setDepartments(deptList);

        const map: Record<number, Department> = {};
        for (const dept of deptList) {
          map[dept.id] = dept;
        }
        setDeptMap(map);
      } catch (err) {
        if (active) setError(extractApiError(err));
      } finally {
        if (active) setIsLoading(false);
      }
    }

    const timer = window.setTimeout(loadQueue, 200);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [search, statusFilter, departmentFilter, overdueOnly]);

  const activeQueueCount = stats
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
            {user?.role === "admin"
              ? "Admin SLA & Application Queue"
              : "PIO Department Queue"}
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            {user?.role === "admin"
              ? "Assign officers, monitor statutory deadlines, and manage escalations across all departments."
              : "Review assigned and incoming RTI requests for your department."}
          </p>
        </div>

        {user?.role === "admin" ? (
          <Link
            to="/staff/users"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-4 py-2 text-sm font-medium text-slate-200 transition hover:border-sky-500/50 hover:text-white"
          >
            Manage Officers &amp; Admins
          </Link>
        ) : null}
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Total
            </span>
            <Inbox className="h-4 w-4 text-sky-400" />
          </div>
          <p className="mt-2.5 text-2xl font-bold text-white tabular-nums">
            {stats?.total ?? "—"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Active Queue
            </span>
            <Clock className="h-4 w-4 text-indigo-400" />
          </div>
          <p className="mt-2.5 text-2xl font-bold text-white tabular-nums">
            {stats ? activeQueueCount : "—"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Under Review
            </span>
            <FileSearch className="h-4 w-4 text-amber-400" />
          </div>
          <p className="mt-2.5 text-2xl font-bold text-white tabular-nums">
            {stats?.under_review ?? "—"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
          <div className="flex items-center justify-between text-slate-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Resolved
            </span>
            <CheckCircle2 className="h-4 w-4 text-emerald-400" />
          </div>
          <p className="mt-2.5 text-2xl font-bold text-white tabular-nums">
            {stats ? resolvedCount : "—"}
          </p>
        </div>

        <div className="rounded-xl border border-rose-500/30 bg-rose-950/20 p-4">
          <div className="flex items-center justify-between text-rose-300/80">
            <span className="text-xs font-medium uppercase tracking-wider">
              Overdue SLA
            </span>
            <AlertTriangle className="h-4 w-4 text-rose-400" />
          </div>
          <p className="mt-2.5 text-2xl font-bold text-rose-300 tabular-nums">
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
            placeholder="Search by ref no. or title..."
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

        {user?.role === "admin" ? (
          <select
            value={departmentFilter}
            onChange={(e) =>
              setDepartmentFilter(e.target.value ? Number(e.target.value) : "")
            }
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            <option value="">All Departments</option>
            {departments.map((dept) => (
              <option key={dept.id} value={dept.id}>
                [{dept.code}] {dept.name}
              </option>
            ))}
          </select>
        ) : null}

        <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-200 select-none">
          <input
            type="checkbox"
            checked={overdueOnly}
            onChange={(e) => setOverdueOnly(e.target.checked)}
            className="h-4 w-4 rounded border-slate-600 bg-slate-900 text-rose-500 focus:ring-rose-500"
          />
          <span className={overdueOnly ? "font-semibold text-rose-300" : ""}>
            Overdue Only
          </span>
        </label>
      </div>

      {error ? (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      ) : null}

      {isLoading ? (
        <StaffQueueSkeleton />
      ) : applications.length === 0 ? (
        <div className="rounded-xl border border-dashed border-slate-800 bg-slate-900/30 p-10 text-center">
          <p className="text-base font-medium text-slate-200">
            {search || statusFilter || departmentFilter || overdueOnly
              ? "No RTI applications match your filters"
              : "No RTI applications in this queue"}
          </p>
          <p className="mt-1 text-sm text-slate-400">
            {search || statusFilter || departmentFilter || overdueOnly
              ? "Try resetting your search, department, status, or overdue filter."
              : "New applications routed to your queue will appear here."}
          </p>
          {search || statusFilter || departmentFilter || overdueOnly ? (
            <button
              type="button"
              onClick={() => {
                setSearch("");
                setStatusFilter("");
                setDepartmentFilter("");
                setOverdueOnly(false);
              }}
              className="mt-4 inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-800 px-4 py-2 text-sm font-medium text-slate-200 transition hover:bg-slate-700"
            >
              <RotateCcw className="h-4 w-4" />
              Clear Filters
            </button>
          ) : null}
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 bg-slate-950/70 text-xs uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-4 py-3.5">Ref No.</th>
                <th className="px-4 py-3.5">Subject</th>
                <th className="px-4 py-3.5">Department</th>
                <th className="px-4 py-3.5">Status</th>
                <th className="px-4 py-3.5">SLA Deadline</th>
                <th className="px-4 py-3.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {applications.map((app) => {
                const dept = deptMap[app.department_id];
                return (
                  <tr
                    key={app.id}
                    className={`transition hover:bg-slate-800/40 ${
                      app.is_overdue ? "bg-rose-950/10" : ""
                    }`}
                  >
                    <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-semibold text-sky-400">
                      <div className="flex items-center gap-1.5">
                        {app.reference_number}
                        {app.is_urgent ? (
                          <span title="Urgent (48h Life & Liberty)">
                            <Flame className="h-3.5 w-3.5 text-amber-400" />
                          </span>
                        ) : null}
                      </div>
                    </td>
                    <td className="max-w-xs px-4 py-3.5">
                      <Link
                        to={`/applications/${app.id}`}
                        className="font-medium text-slate-100 hover:text-sky-300"
                      >
                        {app.title}
                      </Link>
                      <p className="mt-0.5 text-xs text-slate-400">
                        Filed {formatDate(app.filed_on)}
                      </p>
                    </td>
                    <td className="whitespace-nowrap px-4 py-3.5 text-xs text-slate-300">
                      {dept ? `${dept.code} — ${dept.name}` : `#${app.department_id}`}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3.5">
                      <StatusBadge status={app.status} />
                    </td>
                    <td className="whitespace-nowrap px-4 py-3.5">
                      <div className="flex flex-col items-start gap-1">
                        <SlaBadge
                          isOverdue={app.is_overdue}
                          daysRemaining={app.days_remaining}
                          status={app.status}
                          isUrgent={app.is_urgent}
                        />
                        <span className="text-[11px] text-slate-400">
                          Due {formatDate(app.due_date)}
                        </span>
                      </div>
                    </td>
                    <td className="whitespace-nowrap px-4 py-3.5 text-right">
                      <Link
                        to={`/applications/${app.id}`}
                        className="inline-flex items-center rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-sky-500/50 hover:bg-slate-700"
                      >
                        Inspect
                      </Link>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
