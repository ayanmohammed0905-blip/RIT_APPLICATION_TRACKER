import { useEffect, useState, type ChangeEvent, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  Flame,
  Loader2,
  Paperclip,
  Send,
} from "lucide-react";
import { applicationsApi, departmentsApi } from "../api/endpoints";
import { extractApiError } from "../api/client";
import { useToast } from "../context/ToastContext";
import type { Department } from "../types";

const MAX_BYTES = 10 * 1024 * 1024;

export function NewApplicationPage() {
  const navigate = useNavigate();
  const toast = useToast();

  const [departments, setDepartments] = useState<Department[]>([]);
  const [departmentId, setDepartmentId] = useState<string>("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [applicantAddress, setApplicantAddress] = useState("");
  const [isBpl, setIsBpl] = useState(false);
  const [isUrgent, setIsUrgent] = useState(false);
  const [initialFile, setInitialFile] = useState<File | null>(null);

  const [isLoadingDepts, setIsLoadingDepts] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    departmentsApi
      .list()
      .then((list) => {
        if (!active) return;
        setDepartments(list);
        if (list.length > 0) {
          setDepartmentId(String(list[0].id));
        }
      })
      .catch((err) => {
        if (active) setError(extractApiError(err));
      })
      .finally(() => {
        if (active) setIsLoadingDepts(false);
      });
    return () => {
      active = false;
    };
  }, []);

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0] ?? null;
    if (file && file.size > MAX_BYTES) {
      setError("Attachment exceeds the 10 MB maximum limit.");
      event.target.value = "";
      return;
    }
    setError(null);
    setInitialFile(file);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (!departmentId) {
      setError("Please select a public department.");
      return;
    }

    setIsSubmitting(true);
    try {
      const created = await applicationsApi.create({
        title: title.trim(),
        description: description.trim(),
        department_id: Number(departmentId),
        applicant_address: applicantAddress.trim() || undefined,
        is_bpl: isBpl,
        is_urgent: isUrgent,
      });

      if (initialFile) {
        await applicationsApi.uploadAttachment(created.id, initialFile);
      }

      toast.success(
        `RTI application ${created.reference_number} filed successfully.`
      );
      navigate(`/applications/${created.id}`, { replace: true });
    } catch (err) {
      const msg = extractApiError(err);
      setError(msg);
      toast.error(msg);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <Link
          to="/citizen"
          className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-sky-300"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to My Applications
        </Link>
        <h1 className="mt-3 text-2xl font-bold tracking-tight text-white">
          File New RTI Application
        </h1>
        <p className="mt-1 text-sm text-slate-400">
          Submit an official Right to Information request to a public department.
        </p>
      </div>

      {error ? (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-300">
          {error}
        </div>
      ) : null}

      <form
        onSubmit={handleSubmit}
        className="space-y-5 rounded-2xl border border-slate-800 bg-slate-900/60 p-6 sm:p-8"
      >
        <div>
          <label
            htmlFor="rti-dept"
            className="block text-xs font-medium uppercase tracking-wider text-slate-300"
          >
            Public Department
          </label>
          <select
            id="rti-dept"
            required
            disabled={isLoadingDepts}
            value={departmentId}
            onChange={(e) => setDepartmentId(e.target.value)}
            className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            {isLoadingDepts ? (
              <option value="">Loading departments...</option>
            ) : (
              departments.map((dept) => (
                <option key={dept.id} value={dept.id}>
                  [{dept.code}] {dept.name}
                </option>
              ))
            )}
          </select>
        </div>

        <div>
          <label
            htmlFor="rti-title"
            className="block text-xs font-medium uppercase tracking-wider text-slate-300"
          >
            Subject / Title
          </label>
          <input
            id="rti-title"
            type="text"
            required
            minLength={5}
            maxLength={255}
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g., Ward 12 Road Repair Expenditure Breakdown FY 2025-26"
            className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
          />
        </div>

        <div>
          <label
            htmlFor="rti-description"
            className="block text-xs font-medium uppercase tracking-wider text-slate-300"
          >
            Information Requested (Detailed Description)
          </label>
          <textarea
            id="rti-description"
            required
            minLength={10}
            rows={5}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Specify the exact records, time period, and details sought under the RTI Act..."
            className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
          />
        </div>

        <div>
          <label
            htmlFor="rti-address"
            className="block text-xs font-medium uppercase tracking-wider text-slate-300"
          >
            Applicant Correspondence Address{" "}
            <span className="text-slate-500">(optional)</span>
          </label>
          <textarea
            id="rti-address"
            rows={2}
            value={applicantAddress}
            onChange={(e) => setApplicantAddress(e.target.value)}
            placeholder="House/Flat No., Street, City, PIN"
            className="mt-1.5 w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-slate-800 bg-slate-950/60 p-4 transition hover:border-slate-700">
            <input
              type="checkbox"
              checked={isBpl}
              onChange={(e) => setIsBpl(e.target.checked)}
              className="mt-0.5 h-4 w-4 rounded border-slate-600 bg-slate-900 text-sky-500 focus:ring-sky-500"
            />
            <div>
              <span className="block text-sm font-medium text-slate-100">
                Below Poverty Line (BPL)
              </span>
              <span className="mt-0.5 block text-xs text-slate-400">
                Eligible for statutory RTI application fee exemption.
              </span>
            </div>
          </label>

          <label className="flex cursor-pointer items-start gap-3 rounded-xl border border-amber-500/30 bg-amber-950/15 p-4 transition hover:border-amber-500/50">
            <input
              type="checkbox"
              checked={isUrgent}
              onChange={(e) => setIsUrgent(e.target.checked)}
              className="mt-0.5 h-4 w-4 rounded border-slate-600 bg-slate-900 text-amber-500 focus:ring-amber-500"
            />
            <div>
              <span className="flex items-center gap-1.5 text-sm font-medium text-amber-200">
                <Flame className="h-3.5 w-3.5 text-amber-400" />
                Urgent (Life &amp; Liberty)
              </span>
              <span className="mt-0.5 block text-xs text-slate-400">
                Sets 48-hour statutory deadline instead of standard 30 days.
              </span>
            </div>
          </label>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
          <label
            htmlFor="rti-attachment"
            className="flex items-center gap-2 text-xs font-medium uppercase tracking-wider text-slate-300"
          >
            <Paperclip className="h-4 w-4 text-sky-400" />
            Supporting Document (Optional, max 10 MB)
          </label>
          <input
            id="rti-attachment"
            type="file"
            accept=".pdf,.png,.jpg,.jpeg,.docx"
            onChange={handleFileChange}
            className="mt-2 block w-full text-xs text-slate-300 file:mr-4 file:rounded-lg file:border file:border-slate-700 file:bg-slate-800 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-slate-200 hover:file:bg-slate-700"
          />
          {initialFile ? (
            <p className="mt-1.5 text-xs text-sky-300">
              Selected: {initialFile.name}
            </p>
          ) : null}
        </div>

        <div className="flex items-center justify-end gap-3 pt-2">
          <Link
            to="/citizen"
            className="rounded-lg border border-slate-700 px-4 py-2.5 text-sm font-medium text-slate-300 hover:bg-slate-800"
          >
            Cancel
          </Link>
          <button
            type="submit"
            disabled={isSubmitting || isLoadingDepts}
            className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-5 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-60"
          >
            {isSubmitting ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Submitting...
              </>
            ) : (
              <>
                <Send className="h-4 w-4" />
                Submit RTI Application
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
