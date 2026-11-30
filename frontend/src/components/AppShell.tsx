import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  FilePlus2,
  LayoutDashboard,
  LogOut,
  Scale,
  ShieldCheck,
  Users,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { homePathForRole } from "../utils/format";

export function AppShell() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user) return null;

  const isCitizen = user.role === "citizen";
  const isAdmin = user.role === "admin";

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium transition ${
      isActive
        ? "bg-sky-500/15 text-sky-300 border border-sky-500/30"
        : "text-slate-300 hover:bg-slate-800/80 hover:text-white border border-transparent"
    }`;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="sticky top-0 z-30 border-b border-slate-800/90 bg-slate-950/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3 sm:px-6">
          <div className="flex items-center gap-6">
            <Link
              to={homePathForRole(user.role)}
              className="flex items-center gap-2.5 font-semibold tracking-tight text-white"
            >
              <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-sky-500/15 border border-sky-500/30 text-sky-400">
                <Scale className="h-5 w-5" />
              </span>
              <div>
                <span className="block text-sm font-bold leading-tight">
                  RTI Tracker
                </span>
                <span className="block text-[11px] font-normal text-slate-400">
                  Right to Information Portal
                </span>
              </div>
            </Link>

            <nav className="flex flex-wrap items-center gap-1.5">
              {isCitizen ? (
                <>
                  <NavLink to="/citizen" end className={navLinkClass}>
                    <LayoutDashboard className="h-4 w-4" />
                    My Applications
                  </NavLink>
                  <NavLink to="/citizen/new" className={navLinkClass}>
                    <FilePlus2 className="h-4 w-4" />
                    File New RTI
                  </NavLink>
                </>
              ) : (
                <>
                  <NavLink to="/staff" end className={navLinkClass}>
                    <LayoutDashboard className="h-4 w-4" />
                    Case Queue
                  </NavLink>
                  {isAdmin ? (
                    <NavLink to="/staff/users" className={navLinkClass}>
                      <Users className="h-4 w-4" />
                      User Management
                    </NavLink>
                  ) : null}
                </>
              )}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-medium text-slate-100">{user.name}</p>
              <p className="text-xs text-slate-400">{user.email}</p>
            </div>
            <span className="inline-flex items-center gap-1 rounded-full border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs font-medium uppercase tracking-wider text-sky-300">
              <ShieldCheck className="h-3.5 w-3.5" />
              {user.role}
            </span>
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-rose-500/50 hover:bg-rose-500/10 hover:text-rose-300"
            >
              <LogOut className="h-3.5 w-3.5" />
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6 sm:py-8">
        <Outlet />
      </main>
    </div>
  );
}
