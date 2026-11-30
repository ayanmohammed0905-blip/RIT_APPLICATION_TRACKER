import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Loader2, Plus, Shield, UserPlus, Users, X } from "lucide-react";
import { departmentsApi, usersApi } from "../api/endpoints";
import { extractApiError } from "../api/client";
import { StaffQueueSkeleton } from "../components/Skeleton";
import { useToast } from "../context/ToastContext";
import type { Department, User, UserRole } from "../types";
import { formatDate } from "../utils/format";

export function UsersManagementPage() {
  const toast = useToast();
  const [users, setUsers] = useState<User[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [deptMap, setDeptMap] = useState<Record<number, Department>>({});
  const [roleFilter, setRoleFilter] = useState<UserRole | "">("");

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Modal state
  const [showModal, setShowModal] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<"officer" | "admin">("officer");
  const [departmentId, setDepartmentId] = useState("");
  const [formError, setFormError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const loadData = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const [userList, deptList] = await Promise.all([
        usersApi.list(roleFilter),
        departmentsApi.list(),
      ]);
      setUsers(userList);
      setDepartments(deptList);
      const map: Record<number, Department> = {};
      for (const d of deptList) map[d.id] = d;
      setDeptMap(map);
      if (!departmentId && deptList.length > 0) {
        setDepartmentId(String(deptList[0].id));
      }
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setIsLoading(false);
    }
  }, [roleFilter, departmentId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  async function handleCreateUser(event: FormEvent) {
    event.preventDefault();
    setFormError(null);
    if (password.length < 8) {
      setFormError("Password must be at least 8 characters long.");
      return;
    }
    if (role === "officer" && !departmentId) {
      setFormError("Department is required for an officer.");
      return;
    }

    setIsSubmitting(true);
    try {
      await usersApi.create({
        name: name.trim(),
        email: email.trim(),
        phone: phone.trim() || undefined,
        password,
        role,
        department_id: role === "officer" ? Number(departmentId) : null,
      });
      setShowModal(false);
      toast.success(`Created ${role} account for ${name.trim()}.`);
      setName("");
      setEmail("");
      setPhone("");
      setPassword("");
      await loadData();
    } catch (err) {
      const msg = extractApiError(err);
      setFormError(msg);
      toast.error(msg);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            User &amp; PIO Management
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            View registered users and provision departmental Public Information
            Officers or administrators.
          </p>
        </div>

        <button
          type="button"
          onClick={() => {
            setFormError(null);
            setShowModal(true);
          }}
          className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
        >
          <UserPlus className="h-4 w-4" />
          Add Officer / Admin
        </button>
      </div>

      {/* Role Filter Pills */}
      <div className="flex flex-wrap items-center gap-2">
        {(["", "citizen", "officer", "admin"] as const).map((r) => (
          <button
            key={r || "all"}
            type="button"
            onClick={() => setRoleFilter(r)}
            className={`rounded-lg border px-3.5 py-1.5 text-xs font-medium uppercase tracking-wider transition ${
              roleFilter === r
                ? "border-sky-500/40 bg-sky-500/15 text-sky-300"
                : "border-slate-800 bg-slate-900/60 text-slate-300 hover:bg-slate-800"
            }`}
          >
            {r || "All Roles"}
          </button>
        ))}
      </div>

      {error ? (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      ) : null}

      {isLoading ? (
        <StaffQueueSkeleton />
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-900/60">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-800 bg-slate-950/70 text-xs uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-4 py-3.5">User</th>
                <th className="px-4 py-3.5">Role</th>
                <th className="px-4 py-3.5">Department</th>
                <th className="px-4 py-3.5">Phone</th>
                <th className="px-4 py-3.5">Joined</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {users.map((u) => {
                const dept = u.department_id ? deptMap[u.department_id] : null;
                return (
                  <tr key={u.id} className="hover:bg-slate-800/40">
                    <td className="px-4 py-3.5">
                      <p className="font-medium text-white">{u.name}</p>
                      <p className="text-xs text-slate-400">{u.email}</p>
                    </td>
                    <td className="px-4 py-3.5">
                      <span className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-800 px-2.5 py-0.5 text-xs font-medium uppercase text-sky-300">
                        {u.role === "admin" ? (
                          <Shield className="h-3 w-3" />
                        ) : (
                          <Users className="h-3 w-3" />
                        )}
                        {u.role}
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-xs text-slate-300">
                      {dept ? `[${dept.code}] ${dept.name}` : "—"}
                    </td>
                    <td className="px-4 py-3.5 text-xs text-slate-400">
                      {u.phone ?? "—"}
                    </td>
                    <td className="px-4 py-3.5 text-xs text-slate-400">
                      {formatDate(u.created_at)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {/* Create Officer / Admin Modal */}
      {showModal ? (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-2xl">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-white">
                Create Staff Account
              </h2>
              <button
                type="button"
                onClick={() => setShowModal(false)}
                className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {formError ? (
              <div className="mt-4 rounded-lg border border-rose-500/40 bg-rose-500/10 px-3 py-2.5 text-xs text-rose-300">
                {formError}
              </div>
            ) : null}

            <form onSubmit={handleCreateUser} className="mt-5 space-y-4">
              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-300">
                  Full Name
                </label>
                <input
                  type="text"
                  required
                  minLength={2}
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-300">
                  Email
                </label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="pio.new@rti.example.com"
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <label className="block text-xs font-medium uppercase tracking-wider text-slate-300">
                    Role
                  </label>
                  <select
                    value={role}
                    onChange={(e) =>
                      setRole(e.target.value as "officer" | "admin")
                    }
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  >
                    <option value="officer">Officer (PIO)</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-medium uppercase tracking-wider text-slate-300">
                    Phone (optional)
                  </label>
                  <input
                    type="tel"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  />
                </div>
              </div>

              {role === "officer" ? (
                <div>
                  <label className="block text-xs font-medium uppercase tracking-wider text-slate-300">
                    Assigned Department
                  </label>
                  <select
                    required
                    value={departmentId}
                    onChange={(e) => setDepartmentId(e.target.value)}
                    className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                  >
                    {departments.map((d) => (
                      <option key={d.id} value={d.id}>
                        [{d.code}] {d.name}
                      </option>
                    ))}
                  </select>
                </div>
              ) : null}

              <div>
                <label className="block text-xs font-medium uppercase tracking-wider text-slate-300">
                  Initial Password (min 8 chars)
                </label>
                <input
                  type="password"
                  required
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div className="flex justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="rounded-lg border border-slate-700 px-4 py-2 text-sm font-medium text-slate-300 hover:bg-slate-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-sky-400 disabled:opacity-60"
                >
                  {isSubmitting ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Plus className="h-4 w-4" />
                  )}
                  Create Account
                </button>
              </div>
            </form>
          </div>
        </div>
      ) : null}
    </div>
  );
}
