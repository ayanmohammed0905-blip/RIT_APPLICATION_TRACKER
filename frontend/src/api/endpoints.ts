import { apiClient } from "./client";
import type {
  Application,
  ApplicationDetail,
  ApplicationStatus,
  Attachment,
  CreateApplicationPayload,
  CreateStaffUserPayload,
  Department,
  LoginResponse,
  PaginatedApplications,
  RegisterPayload,
  StatsSummary,
  User,
  UserRole,
} from "../types";

export const authApi = {
  async login(email: string, password: string): Promise<LoginResponse> {
    const { data } = await apiClient.post<LoginResponse>("/auth/login", {
      email,
      password,
    });
    return data;
  },

  async register(payload: RegisterPayload): Promise<User> {
    const { data } = await apiClient.post<User>("/auth/register", payload);
    return data;
  },

  async me(): Promise<User> {
    const { data } = await apiClient.get<User>("/auth/me");
    return data;
  },
};

export const departmentsApi = {
  async list(): Promise<Department[]> {
    const { data } = await apiClient.get<Department[]>("/departments");
    return data;
  },
};

export interface ApplicationListParams {
  skip?: number;
  limit?: number;
  status?: ApplicationStatus | "";
  department_id?: number | "";
  search?: string;
  overdue_only?: boolean;
}

export const applicationsApi = {
  async list(params: ApplicationListParams = {}): Promise<PaginatedApplications> {
    const cleanParams: Record<string, string | number | boolean> = {};
    if (params.skip !== undefined) cleanParams.skip = params.skip;
    if (params.limit !== undefined) cleanParams.limit = params.limit;
    if (params.status) cleanParams.status = params.status;
    if (params.department_id) cleanParams.department_id = params.department_id;
    if (params.search?.trim()) cleanParams.search = params.search.trim();
    if (params.overdue_only) cleanParams.overdue_only = true;

    const { data } = await apiClient.get<PaginatedApplications>("/applications", {
      params: cleanParams,
    });
    return data;
  },

  async getById(id: number | string): Promise<ApplicationDetail> {
    const { data } = await apiClient.get<ApplicationDetail>(`/applications/${id}`);
    return data;
  },

  async create(payload: CreateApplicationPayload): Promise<Application> {
    const { data } = await apiClient.post<Application>("/applications", payload);
    return data;
  },

  async assignOfficer(
    applicationId: number,
    officerId: number,
    remarks?: string
  ): Promise<ApplicationDetail> {
    const { data } = await apiClient.patch<ApplicationDetail>(
      `/applications/${applicationId}/assign`,
      {
        officer_id: officerId,
        remarks: remarks?.trim() || undefined,
      }
    );
    return data;
  },

  async updateStatus(
    applicationId: number,
    status: ApplicationStatus,
    remarks: string
  ): Promise<ApplicationDetail> {
    const { data } = await apiClient.patch<ApplicationDetail>(
      `/applications/${applicationId}/status`,
      {
        status,
        remarks,
      }
    );
    return data;
  },

  async uploadAttachment(applicationId: number, file: File): Promise<Attachment> {
    const formData = new FormData();
    formData.append("file", file);
    const { data } = await apiClient.post<Attachment>(
      `/applications/${applicationId}/attachments`,
      formData
    );
    return data;
  },

  async downloadAttachment(attachmentId: number, originalFilename: string): Promise<void> {
    const response = await apiClient.get<Blob>(
      `/attachments/${attachmentId}/download`,
      { responseType: "blob" }
    );
    const blobUrl = URL.createObjectURL(response.data);
    const anchor = document.createElement("a");
    anchor.href = blobUrl;
    anchor.download = originalFilename;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(blobUrl);
  },
};

export const statsApi = {
  async summary(): Promise<StatsSummary> {
    const { data } = await apiClient.get<StatsSummary>("/stats/summary");
    return data;
  },
};

export const usersApi = {
  async list(role?: UserRole | ""): Promise<User[]> {
    const params = role ? { role } : undefined;
    const { data } = await apiClient.get<User[]>("/users", { params });
    return data;
  },

  async create(payload: CreateStaffUserPayload): Promise<User> {
    const { data } = await apiClient.post<User>("/users", payload);
    return data;
  },
};
