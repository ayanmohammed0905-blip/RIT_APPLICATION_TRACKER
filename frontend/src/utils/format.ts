import type { ApplicationStatus, UserRole } from "../types";

export const STATUS_LABELS: Record<ApplicationStatus, string> = {
  submitted: "Submitted",
  assigned: "Assigned",
  under_review: "Under Review",
  info_requested: "Info Requested",
  in_progress: "In Progress",
  replied: "Replied",
  approved: "Approved",
  rejected: "Rejected",
  transferred: "Transferred",
  appealed: "Appealed",
  closed: "Closed",
};

export const VALID_STATUS_TRANSITIONS: Record<ApplicationStatus, ApplicationStatus[]> = {
  submitted: ["under_review", "rejected", "closed"],
  assigned: ["under_review", "info_requested", "approved", "rejected", "closed"],
  under_review: ["info_requested", "approved", "rejected", "closed"],
  info_requested: ["under_review", "approved", "rejected", "closed"],
  in_progress: ["info_requested", "approved", "rejected", "closed"],
  replied: ["approved", "closed"],
  approved: ["closed"],
  transferred: ["under_review", "closed"],
  appealed: ["under_review", "approved", "rejected", "closed"],
  rejected: [],
  closed: [],
};

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return "—";
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return iso;
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(dt);
}

export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return iso;
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
  }).format(dt);
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function homePathForRole(role: UserRole): string {
  return role === "citizen" ? "/citizen" : "/staff";
}
