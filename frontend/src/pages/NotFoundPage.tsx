import { Link } from "react-router-dom";
import { ArrowLeft, FileQuestion } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { homePathForRole } from "../utils/format";

export function NotFoundPage() {
  const { user } = useAuth();
  const targetPath = user ? homePathForRole(user.role) : "/login";

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950 p-6 text-slate-100">
      <div className="max-w-md w-full rounded-2xl border border-slate-800 bg-slate-900/70 p-8 text-center shadow-2xl shadow-black/40">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl border border-sky-500/30 bg-sky-500/10 text-sky-400">
          <FileQuestion className="h-6 w-6" />
        </div>

        <p className="mt-4 font-mono text-xs font-semibold uppercase tracking-widest text-sky-400">
          Error 404
        </p>
        <h1 className="mt-2 text-2xl font-bold text-white">Page not found</h1>
        <p className="mt-2 text-sm text-slate-400">
          The page or RTI route you requested does not exist or has been moved.
        </p>

        <Link
          to={targetPath}
          className="mt-6 inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400"
        >
          <ArrowLeft className="h-4 w-4" />
          {user ? "Return to Dashboard" : "Go to Sign In"}
        </Link>
      </div>
    </div>
  );
}
