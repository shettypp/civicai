import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "./AuthProvider";

export function AuthGuard() {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="flex h-screen items-center justify-center text-muted-foreground">Loading…</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}
