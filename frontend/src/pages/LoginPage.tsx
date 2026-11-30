import { useState, type FormEvent } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import {
  Clock,
  FileCheck2,
  Loader2,
  Lock,
  Mail,
  Scale,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { extractApiError } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { homePathForRole } from "../utils/format";

interface DemoAccount {
  label: string;
  role: string;
  email: string;
  password: string;
  badgeClass: string;
}

const DEMO_ACCOUNTS: DemoAccount[] = [
  {
    label: "Citizen (Aarav)",
    role: "citizen",
    email: "aarav.sharma@example.com",
    password: "Citizen@1234",
    badgeClass:
      "border-sky-500/30 bg-sky-500/10 text-sky-300 hover:bg-sky-500/20",
  },
  {
    label: "PIO Officer (Finance)",
    role: "officer",
    email: "pio.finance@rti.example.com",
    password: "Officer@1234",
    badgeClass:
      "border-amber-500/30 bg-amber-500/10 text-amber-300 hover:bg-amber-500/20",
  },
  {
    label: "PIO Officer (Education)",
    role: "officer",
    email: "pio.education@rti.example.com",
    password: "Officer@1234",
    badgeClass:
      "border-indigo-500/30 bg-indigo-500/10 text-indigo-300 hover:bg-indigo-500/20",
  },
  {
    label: "System Admin",
    role: "admin",
    email: "admin@rti.example.com",
    password: "Admin@1234",
    badgeClass:
      "border-emerald-500/30 bg-emerald-500/10 text-emerald-300 hover:bg-emerald-500/20",
  },
];

export function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (user) {
    return <Navigate to={homePathForRole(user.role)} replace />;
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setIsSubmitting(true);
    try {
      const loggedInUser = await login(email.trim(), password);
      navigate(homePathForRole(loggedInUser.role), { replace: true });
    } catch (err) {
      setError(extractApiError(err));
    } finally {
      setIsSubmitting(false);
    }
  }

  function applyDemo(demo: DemoAccount) {
    setEmail(demo.email);
    setPassword(demo.password);
    setError(null);
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 lg:grid lg:grid-cols-12">
      {/* Left Civic Showcase */}
      <div className="relative flex flex-col justify-between border-b border-slate-800/80 bg-gradient-to-br from-slate-900 via-slate-950 to-slate-950 p-8 lg:col-span-7 lg:border-b-0 lg:border-r lg:p-14">
        <div>
          <div className="inline-flex items-center gap-2.5 rounded-full border border-sky-500/30 bg-sky-500/10 px-3.5 py-1.5 text-xs font-medium text-sky-300">
            <Scale className="h-4 w-4" />
            Right to Information Transparency Portal
          </div>

          <h1 className="mt-6 text-3xl font-bold tracking-tight text-white sm:text-4xl">
            RTI Application Tracker
          </h1>
          <p className="mt-4 max-w-xl text-base leading-relaxed text-slate-300">
            File Right to Information requests online, monitor statutory 30-day
            and 48-hour urgent SLAs, and inspect an immutable audit timeline of
            every officer and department action.
          </p>

          <div className="mt-8 grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
              <Clock className="h-5 w-5 text-sky-400" />
              <h2 className="mt-3 text-sm font-semibold text-white">
                Statutory SLA
              </h2>
              <p className="mt-1 text-xs text-slate-400">
                Automated 30-day countdown and 48-hour life &amp; liberty alerts.
              </p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
              <FileCheck2 className="h-5 w-5 text-emerald-400" />
              <h2 className="mt-3 text-sm font-semibold text-white">
                Audit Timeline
              </h2>
              <p className="mt-1 text-xs text-slate-400">
                Every status change and PIO reply is logged chronologically.
              </p>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4">
              <ShieldCheck className="h-5 w-5 text-amber-400" />
              <h2 className="mt-3 text-sm font-semibold text-white">
                Role Isolation
              </h2>
              <p className="mt-1 text-xs text-slate-400">
                Citizens see only their own RTIs; PIOs handle their department.
              </p>
            </div>
          </div>
        </div>

        {/* Quick Demo Credential Badges */}
        <div className="mt-10 rounded-xl border border-slate-800 bg-slate-900/70 p-5">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-300">
            <Sparkles className="h-4 w-4 text-sky-400" />
            Quick Demo Credentials (Click to Autofill)
          </div>
          <div className="mt-3 grid gap-2.5 sm:grid-cols-2">
            {DEMO_ACCOUNTS.map((demo) => (
              <button
                key={demo.email}
                type="button"
                onClick={() => applyDemo(demo)}
                className={`flex flex-col items-start rounded-lg border px-3.5 py-2.5 text-left transition ${demo.badgeClass}`}
              >
                <span className="text-xs font-semibold">{demo.label}</span>
                <span className="mt-0.5 text-[11px] opacity-85">
                  {demo.email}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Right Login Form */}
      <div className="flex items-center justify-center p-6 sm:p-10 lg:col-span-5">
        <div className="w-full max-w-md rounded-2xl border border-slate-800 bg-slate-900/60 p-7 shadow-2xl shadow-black/40">
          <h2 className="text-xl font-bold text-white">Sign in to your account</h2>
          <p className="mt-1.5 text-sm text-slate-400">
            Access your citizen portal or department PIO workspace.
          </p>

          {error ? (
            <div className="mt-5 rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-300">
              {error}
            </div>
          ) : null}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label
                htmlFor="login-email"
                className="block text-xs font-medium uppercase tracking-wider text-slate-300"
              >
                Email Address
              </label>
              <div className="relative mt-1.5">
                <Mail className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <input
                  id="login-email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 py-2.5 pl-10 pr-3 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
                />
              </div>
            </div>

            <div>
              <label
                htmlFor="login-password"
                className="block text-xs font-medium uppercase tracking-wider text-slate-300"
              >
                Password
              </label>
              <div className="relative mt-1.5">
                <Lock className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <input
                  id="login-password"
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-lg border border-slate-700 bg-slate-950 py-2.5 pl-10 pr-3 text-sm text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-60"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Signing in...
                </>
              ) : (
                "Sign In"
              )}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-400">
            New citizen applicant?{" "}
            <Link
              to="/register"
              className="font-medium text-sky-400 hover:text-sky-300"
            >
              Create a citizen account
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
