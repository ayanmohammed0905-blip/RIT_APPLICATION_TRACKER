import { useState, type ChangeEvent } from "react";
import {
  Download,
  FileText,
  Loader2,
  Paperclip,
  Upload,
} from "lucide-react";
import { applicationsApi } from "../api/endpoints";
import { extractApiError } from "../api/client";
import { useToast } from "../context/ToastContext";
import type { Attachment } from "../types";
import { formatBytes, formatDateTime } from "../utils/format";

const ALLOWED_ACCEPT = ".pdf,.png,.jpg,.jpeg,.docx";
const MAX_BYTES = 10 * 1024 * 1024;

interface AttachmentsPanelProps {
  applicationId: number;
  attachments: Attachment[];
  onUploaded: (attachment: Attachment) => void;
}

export function AttachmentsPanel({
  applicationId,
  attachments,
  onUploaded,
}: AttachmentsPanelProps) {
  const toast = useToast();
  const [isUploading, setIsUploading] = useState(false);
  const [downloadingId, setDownloadingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleFileSelect(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;

    setError(null);
    if (file.size > MAX_BYTES) {
      const msg = "File exceeds the 10 MB maximum upload size.";
      setError(msg);
      toast.error(msg);
      return;
    }

    setIsUploading(true);
    try {
      const created = await applicationsApi.uploadAttachment(applicationId, file);
      onUploaded(created);
      toast.success(`Uploaded "${created.original_filename}".`);
    } catch (err) {
      const msg = extractApiError(err);
      setError(msg);
      toast.error(msg);
    } finally {
      setIsUploading(false);
    }
  }

  async function handleDownload(att: Attachment) {
    setError(null);
    setDownloadingId(att.id);
    try {
      await applicationsApi.downloadAttachment(att.id, att.original_filename);
      toast.info(`Downloading "${att.original_filename}".`);
    } catch (err) {
      const msg = extractApiError(err);
      setError(msg);
      toast.error(msg);
    } finally {
      setDownloadingId(null);
    }
  }

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Paperclip className="h-4 w-4 text-sky-400" />
          <h3 className="text-base font-semibold text-slate-100">
            Attachments ({attachments.length})
          </h3>
        </div>

        <label className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-sky-500/40 bg-sky-500/15 px-3 py-1.5 text-xs font-medium text-sky-200 transition hover:bg-sky-500/25">
          {isUploading ? (
            <Loader2 className="h-3.5 w-3.5 animate-spin" />
          ) : (
            <Upload className="h-3.5 w-3.5" />
          )}
          <span>{isUploading ? "Uploading..." : "Upload Document"}</span>
          <input
            type="file"
            accept={ALLOWED_ACCEPT}
            disabled={isUploading}
            onChange={handleFileSelect}
            className="hidden"
          />
        </label>
      </div>

      <p className="mt-1.5 text-xs text-slate-400">
        Supported formats: PDF, PNG, JPG, JPEG, DOCX (max 10 MB).
      </p>

      {error ? (
        <div className="mt-3 rounded-lg border border-rose-500/40 bg-rose-500/10 px-3 py-2 text-xs text-rose-300">
          {error}
        </div>
      ) : null}

      {attachments.length === 0 ? (
        <div className="mt-4 rounded-lg border border-dashed border-slate-800 bg-slate-950/50 p-6 text-center text-sm text-slate-400">
          No attachments uploaded for this application yet.
        </div>
      ) : (
        <ul className="mt-4 divide-y divide-slate-800 rounded-lg border border-slate-800 bg-slate-950/50">
          {attachments.map((att) => (
            <li
              key={att.id}
              className="flex flex-wrap items-center justify-between gap-3 px-4 py-3"
            >
              <div className="flex min-w-0 items-center gap-3">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-800 text-sky-400">
                  <FileText className="h-4 w-4" />
                </div>
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium text-slate-100">
                    {att.original_filename}
                  </p>
                  <p className="text-xs text-slate-400">
                    {formatBytes(att.file_size)} • {formatDateTime(att.created_at)}
                  </p>
                </div>
              </div>

              <button
                type="button"
                onClick={() => handleDownload(att)}
                disabled={downloadingId === att.id}
                className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-slate-600 hover:bg-slate-700 disabled:opacity-50"
              >
                {downloadingId === att.id ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Download className="h-3.5 w-3.5" />
                )}
                Download
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
