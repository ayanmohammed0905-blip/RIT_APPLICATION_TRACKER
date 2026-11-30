import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Building2,
  Calendar,
  CheckCircle2,
  Flame,
  Loader2,
  MapPin,
  Shield,
  UserCheck,
} from "lucide-react";
import { applicationsApi, usersApi } from "../api/endpoints";
import { extractApiError } from "../api/client";
import { AttachmentsPanel } from "../components/AttachmentsPanel";
import { ApplicationDetailSkeleton } from "../components/Skeleton";
import { SlaBadge } from "../components/SlaBadge";
import { StatusBadge } from "../components/StatusBadge";
import { Timeline } from "../components/Timeline";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import type {
  ApplicationDetail,
  ApplicationStatus,
  Attachment,
  User,
} from "../types";
import {
  formatDateTime,
  homePathForRole,
  STATUS_LABELS,
  VALID_STATUS_TRANSITIONS,
} from "../utils/format";

const MAX_BYTES = 10 * 1024 * 1024;

export function ApplicationDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const toast = useToast();

  const [detail, setDetail] = useState<ApplicationDetail | null>(null);
  const [officers, setOfficers] = useState<User[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Admin Assign Officer state
  const [selectedOfficerId, setSelectedOfficerId] = useState("");
  const [assignRemarks, setAssignRemarks] = useState("");
  const [isAssigning, setIsAssigning] = useState(false);

  // Officer / Admin Status Update state
  const [nextStatus, setNextStatus] = useState<ApplicationStatus | "">("");
  const [statusRemarks, setStatusRemarks] = useState("");
  const [responseFile, setResponseFile] = useState<File | null>(null);
  const [isUpdatingStatus, setIsUpdatingStatus] = useState(false);
  const [actionMessage, setActionMessage] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const loadDetail = useCallback(async () => {
    if (!id) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await applicationsApi.getById(id);
      setDetail(data);
      const validNext = VALID_STATUS_TRANSITIONS[data.status] ?? [];
      setNextStatus(validNext[0] ?? "");
      if (data.assigned_officer_id) {
        setSelectedOfficerId(String(data.assigned_officer_id));
      }

      if (user?.role === "admin") {
        const allOfficers = await usersApi.list("officer");
        const deptOfficers = allOfficers.filter(
          (off) => off.department_id === data.department_id && off.is_active
        );
        setOfficers(deptOfficers);
        if (!data.assigned_officer_id && deptOfficers.length > 0) {
          setSelectedOfficerId(String(deptOfficers[0].id));
        }
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setIsLoading(false);
    }
  }, [id, user?.role]);

  useEffect(() => {
    loadDetail();
  }, [loadDetail]);

  async function handleAssign(event: FormEvent) {
    event.preventDefault();
    if (!detail || !selectedOfficerId) return;
    setActionError(null);
    setActionMessage(null);
    setIsAssigning(true);
    try {
      const updated = await applicationsApi.assignOfficer(
        detail.id,
        Number(selectedOfficerId),
        assignRemarks
      );
      setDetail(updated);
      setAssignRemarks("");
      const validNext = VALID_STATUS_TRANSITIONS[updated.status] ?? [];
      setNextStatus(validNext[0] ?? "");
      setActionMessage("Officer assigned and citizen notified.");
      toast.success("Officer assigned successfully.");
    } catch (err) {
      const msg = extractApiError(err);
      setActionError(msg);
      toast.error(msg);
    } finally {
      setIsAssigning(false);
    }
  }

  async function handleStatusUpdate(event: FormEvent) {
    event.preventDefault();
    if (!detail || !nextStatus) return;
    setActionError(null);
    setActionMessage(null);

    if (!statusRemarks.trim()) {
      setActionError("Remarks / official response text is required.");
      return;
    }

    if (responseFile && responseFile.size > MAX_BYTES) {
      setActionError("Attached response file exceeds 10 MB limit.");
      return;
    }

    setIsUpdatingStatus(true);
    try {
      if (responseFile) {
        await applicationsApi.uploadAttachment(detail.id, responseFile);
      }
      const updated = await applicationsApi.updateStatus(
        detail.id,
        nextStatus,
        statusRemarks.trim()
      );
      setDetail(updated);
      setStatusRemarks("");
      setResponseFile(null);
      const validNext = VALID_STATUS_TRANSITIONS[updated.status] ?? [];
      setNextStatus(validNext[0] ?? "");
      const successMsg = `Status updated to "${STATUS_LABELS[updated.status]}" and citizen notified.`;
      setActionMessage(successMsg);
      toast.success(successMsg);
    } catch (err) {
      const msg = extractApiError(err);
      setActionError(msg);
      toast.error(msg);
    } finally {
      setIsUpdatingStatus(false);
    }
  }

  function handleAttachmentAdded(attachment: Attachment) {
    setDetail((prev) =>
      prev
        ? { ...prev, attachments: [...prev.attachments, attachment] }
        : prev
    );
  }

  if (isLoading) {
    return <ApplicationDetailSkeleton />;
  }

  if (error || !detail) {
    return (
      <div className="space-y-4">
        <Link
          to={user ? homePathForRole(user.role) : "/"}
          className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-sky-300"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Dashboard
        </Link>
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-6 text-sm text-rose-300">
          {error ?? "Application not found."}
        </div>
      </div>
    );
  }

  const isStaff = user?.role === "officer" || user?.role === "admin";
  const isAdmin = user?.role === "admin";
  const validTransitions = VALID_STATUS_TRANSITIONS[detail.status] ?? [];
  const isTerminal = validTransitions.length === 0;

  return (
    <div className="space-y-6">
      <div>
        <Link
          to={user ? homePathForRole(user.role) : "/"}
          className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-sky-300"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Dashboard
        </Link>
      </div>

      {/* Header Card */}
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="rounded-lg border border-sky-500/30 bg-sky-500/10 px-3 py-1 font-mono text-xs font-semibold text-sky-300">
                {detail.reference_number}
              </span>
              <StatusBadge status={detail.status} />
              <SlaBadge
                isOverdue={detail.is_overdue}
                daysRemaining={detail.days_remaining}
                status={detail.status}
                isUrgent={detail.is_urgent}
              />
              {detail.is_urgent ? (
                <span className="inline-flex items-center gap-1 rounded-full border border-amber-500/40 bg-amber-500/10 px-2.5 py-0.5 text-xs font-medium text-amber-300">
                  <Flame className="h-3.5 w-3.5" />
                  Urgent 48h SLA
                </span>
              ) : null}
              {detail.is_bpl ? (
                <span className="inline-flex items-center rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-xs font-medium text-emerald-300">
                  BPL Fee Exempt
                </span>
              ) : null}
            </div>

            <h1 className="mt-4 text-2xl font-bold tracking-tight text-white">
              {detail.title}
            </h1>
          </div>
        </div>

        <div className="mt-6 grid gap-4 border-t border-slate-800 pt-5 text-sm sm:grid-cols-2 lg:grid-cols-4">
          <div className="flex items-start gap-2.5">
            <Building2 className="mt-0.5 h-4 w-4 shrink-0 text-sky-400" />
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-400">
                Department
              </p>
              <p className="mt-0.5 font-medium text-slate-100">
                [{detail.department.code}] {detail.department.name}
              </p>
            </div>
          </div>

          <div className="flex items-start gap-2.5">
            <UserCheck className="mt-0.5 h-4 w-4 shrink-0 text-indigo-400" />
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-400">
                Assigned PIO
              </p>
              <p className="mt-0.5 font-medium text-slate-100">
                {detail.assigned_officer
                  ? detail.assigned_officer.name
                  : "Pending Assignment"}
              </p>
              {detail.assigned_officer ? (
                <p className="text-xs text-slate-400">
                  {detail.assigned_officer.email}
                </p>
              ) : null}
            </div>
          </div>

          <div className="flex items-start gap-2.5">
            <Calendar className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-400">
                Filed On
              </p>
              <p className="mt-0.5 font-medium text-slate-100">
                {formatDateTime(detail.filed_on)}
              </p>
            </div>
          </div>

          <div className="flex items-start gap-2.5">
            <Calendar className="mt-0.5 h-4 w-4 shrink-0 text-amber-400" />
            <div>
              <p className="text-xs uppercase tracking-wider text-slate-400">
                Statutory Due Date
              </p>
              <p className="mt-0.5 font-medium text-slate-100">
                {formatDateTime(detail.due_date)}
              </p>
            </div>
          </div>
        </div>

        <div className="mt-6 rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Information Requested
          </h2>
          <p className="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-slate-200">
            {detail.description}
          </p>
          {detail.applicant_address ? (
            <div className="mt-4 flex items-start gap-2 border-t border-slate-800 pt-3 text-xs text-slate-400">
              <MapPin className="mt-0.5 h-3.5 w-3.5 shrink-0 text-slate-500" />
              <span>Applicant Address: {detail.applicant_address}</span>
            </div>
          ) : null}
        </div>
      </div>

      {/* Staff Action Panels */}
      {isStaff ? (
        <div className="space-y-4">
          {actionMessage ? (
            <div className="flex items-center gap-2 rounded-xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-sm text-emerald-300">
              <CheckCircle2 className="h-4 w-4 shrink-0" />
              {actionMessage}
            </div>
          ) : null}
          {actionError ? (
            <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-300">
              {actionError}
            </div>
          ) : null}

          <div className="grid gap-6 lg:grid-cols-2">
            {/* Admin Assign Officer */}
            {isAdmin ? (
              <form
                onSubmit={handleAssign}
                className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-4"
              >
                <div className="flex items-center gap-2">
                  <Shield className="h-4 w-4 text-indigo-400" />
                  <h3 className="text-base font-semibold text-white">
                    Assign Department PIO
                  </h3>
                </div>

                {isTerminal ? (
                  <p className="text-sm text-slate-400">
                    This application is closed/rejected and cannot be reassigned.
                  </p>
                ) : officers.length === 0 ? (
                  <div className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-200">
                    No active PIO officers found for{" "}
                    <strong>{detail.department.name}</strong>.{" "}
                    <Link
                      to="/staff/users"
                      className="underline hover:text-white"
                    >
                      Create one in User Management
                    </Link>
                    .
                  </div>
                ) : (
                  <>
                    <div>
                      <label className="block text-xs font-medium uppercase tracking-wider text-slate-400">
                        Select Officer ({detail.department.code})
                      </label>
                      <select
                        required
                        value={selectedOfficerId}
                        onChange={(e) => setSelectedOfficerId(e.target.value)}
                        className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                      >
                        {officers.map((off) => (
                          <option key={off.id} value={off.id}>
                            {off.name} ({off.email})
                          </option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block text-xs font-medium uppercase tracking-wider text-slate-400">
                        Assignment Note{" "}
                        <span className="text-slate-500">(optional)</span>
                      </label>
                      <input
                        type="text"
                        value={assignRemarks}
                        onChange={(e) => setAssignRemarks(e.target.value)}
                        placeholder="e.g., Routed to departmental PIO for processing"
                        className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
                      />
                    </div>

                    <button
                      type="submit"
                      disabled={isAssigning}
                      className="inline-flex items-center gap-2 rounded-lg bg-indigo-500 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-400 disabled:opacity-60"
                    >
                      {isAssigning ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        <UserCheck className="h-4 w-4" />
                      )}
                      {detail.assigned_officer_id
                        ? "Reassign Officer"
                        : "Assign Officer"}
                    </button>
                  </>
                )}
              </form>
            ) : null}

            {/* Officer / Admin Status Update */}
            <form
              onSubmit={handleStatusUpdate}
              className={`rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-4 ${
                !isAdmin ? "lg:col-span-2" : ""
              }`}
            >
              <h3 className="text-base font-semibold text-white">
                Update Status / Post Official Response
              </h3>

              {isTerminal ? (
                <p className="text-sm text-slate-400">
                  This application is in terminal status (
                  <span className="font-semibold text-slate-200">
                    {STATUS_LABELS[detail.status]}
                  </span>
                  ) and can no longer be modified.
                </p>
              ) : (
                <>
                  <div>
                    <label className="block text-xs font-medium uppercase tracking-wider text-slate-400">
                      Next Status
                    </label>
                    <select
                      required
                      value={nextStatus}
                      onChange={(e) =>
                        setNextStatus(e.target.value as ApplicationStatus)
                      }
                      className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                    >
                      {validTransitions.map((st) => (
                        <option key={st} value={st}>
                          {STATUS_LABELS[st]}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-medium uppercase tracking-wider text-slate-400">
                      Official Remarks / Response Text
                    </label>
                    <textarea
                      required
                      rows={3}
                      value={statusRemarks}
                      onChange={(e) => setStatusRemarks(e.target.value)}
                      placeholder="Enter official PIO findings, clarification request, or disposal remarks..."
                      className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-medium uppercase tracking-wider text-slate-400">
                      Optional Response Attachment
                    </label>
                    <input
                      type="file"
                      accept=".pdf,.png,.jpg,.jpeg,.docx"
                      onChange={(e) =>
                        setResponseFile(e.target.files?.[0] ?? null)
                      }
                      className="mt-1.5 block w-full text-xs text-slate-300 file:mr-3 file:rounded-lg file:border file:border-slate-700 file:bg-slate-800 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-slate-200 hover:file:bg-slate-700"
                    />
                  </div>

                  <button
                    type="submit"
                    disabled={isUpdatingStatus}
                    className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-60"
                  >
                    {isUpdatingStatus ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : null}
                    Update Status &amp; Notify Citizen
                  </button>
                </>
              )}
            </form>
          </div>
        </div>
      ) : null}

      {/* Attachments & Chronological Audit Timeline */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-7 rounded-xl border border-slate-800 bg-slate-900/60 p-5">
          <h3 className="mb-5 text-base font-semibold text-white">
            Audit Timeline ({detail.status_history.length})
          </h3>
          <Timeline entries={detail.status_history} />
        </div>

        <div className="lg:col-span-5">
          <AttachmentsPanel
            applicationId={detail.id}
            attachments={detail.attachments}
            onUploaded={handleAttachmentAdded}
          />
        </div>
      </div>
    </div>
  );
}
