import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppShell } from "./components/AppShell";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { ToastProvider } from "./context/ToastContext";
import { ApplicationDetailPage } from "./pages/ApplicationDetailPage";
import { CitizenDashboardPage } from "./pages/CitizenDashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { NewApplicationPage } from "./pages/NewApplicationPage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { RegisterPage } from "./pages/RegisterPage";
import { StaffDashboardPage } from "./pages/StaffDashboardPage";
import { UsersManagementPage } from "./pages/UsersManagementPage";
import { homePathForRole } from "./utils/format";

function RootRedirect() {
  const { user, isLoading } = useAuth();
  if (isLoading) return null;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={homePathForRole(user.role)} replace />;
}

export function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<RootRedirect />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />

            {/* Citizen Portal */}
            <Route element={<ProtectedRoute allowedRoles={["citizen"]} />}>
              <Route element={<AppShell />}>
                <Route path="/citizen" element={<CitizenDashboardPage />} />
                <Route path="/citizen/new" element={<NewApplicationPage />} />
              </Route>
            </Route>

            {/* Officer & Admin Portal */}
            <Route element={<ProtectedRoute allowedRoles={["officer", "admin"]} />}>
              <Route element={<AppShell />}>
                <Route path="/staff" element={<StaffDashboardPage />} />
              </Route>
            </Route>

            {/* Admin-only User Management */}
            <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
              <Route element={<AppShell />}>
                <Route path="/staff/users" element={<UsersManagementPage />} />
              </Route>
            </Route>

            {/* Shared Application Detail & Action Panel */}
            <Route
              element={
                <ProtectedRoute allowedRoles={["citizen", "officer", "admin"]} />
              }
            >
              <Route element={<AppShell />}>
                <Route path="/applications/:id" element={<ApplicationDetailPage />} />
              </Route>
            </Route>

            {/* 404 Not Found */}
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ToastProvider>
  );
}

export default App;
