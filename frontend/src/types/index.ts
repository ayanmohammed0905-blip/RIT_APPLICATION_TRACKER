export type UserRole = "citizen" | "officer" | "admin";

export type ApplicationStatus =
  | "submitted"
  | "assigned"
  | "under_review"
  | "info_requested"
  | "in_progress"
  | "replied"
  | "approved"
  | "rejected"
  | "transferred"
  | "appealed"
  | "closed";

export interface User {
  id: number;
  name: string;
  email: string;
  phone: string | null;
  role: UserRole;
  department_id: number | null;
  is_active: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  user: {
    id: number;
    name: string;
    role: UserRole;
  };
}

export interface RegisterPayload {
  name: string;
  email: string;
  password: string;
  phone?: string;
}

export interface CreateStaffUserPayload {
  name: string;
  email: string;
  password: string;
  phone?: string;
  role: "officer" | "admin";
  department_id?: number | null;
}

export interface Department {
  id: number;
  name: string;
  code: string;
  description: string | null;
}

export interface OfficerSummary {
  id: number;
  name: string;
  email: string;
  department_id: number | null;
}

export interface StatusHistoryEntry {
  id: number;
  application_id: number;
  from_status: string | null;
  to_status: string;
  changed_by_id: number;
  changed_by_name: string | null;
  changed_by_role: string | null;
  remarks: string | null;
  created_at: string;
}

export interface Attachment {
  id: number;
  application_id: number;
  original_filename: string;
  content_type: string;
  file_size: number;
  uploaded_by: number;
  created_at: string;
}

export interface Application {
  id: number;
  reference_number: string;
  citizen_id: number;
  department_id: number;
  assigned_officer_id: number | null;
  title: string;
  description: string;
  applicant_address: string | null;
  is_bpl: boolean;
  is_urgent: boolean;
  status: ApplicationStatus;
  filed_on: string;
  due_date: string;
  closed_at: string | null;
  is_overdue: boolean;
  days_remaining: number;
  created_at: string;
  updated_at: string;
}

export interface ApplicationDetail extends Application {
  department: Department;
  assigned_officer: OfficerSummary | null;
  attachments: Attachment[];
  status_history: StatusHistoryEntry[];
}

export interface PaginatedApplications {
  total: number;
  skip: number;
  limit: number;
  items: Application[];
}

export interface CreateApplicationPayload {
  title: string;
  description: string;
  department_id: number;
  applicant_address?: string;
  is_bpl: boolean;
  is_urgent: boolean;
}

export interface StatsSummary {
  total: number;
  submitted: number;
  assigned: number;
  under_review: number;
  info_requested: number;
  approved: number;
  rejected: number;
  closed: number;
  overdue: number;
}
