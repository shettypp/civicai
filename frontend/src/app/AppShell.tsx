import { NavLink, Outlet } from "react-router-dom";
import { Map, PlusCircle, ListChecks, LayoutDashboard, BarChart3, Settings } from "lucide-react";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { to: "/", label: "Map", icon: Map },
  { to: "/report", label: "Report Issue", icon: PlusCircle },
  { to: "/my-issues", label: "My Reports", icon: ListChecks },
  { to: "/dashboard", label: "Authority Dashboard", icon: LayoutDashboard },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function AppShell() {
  return (
    <div className="flex h-screen bg-background">
      <aside className="hidden w-60 flex-col border-r border-border bg-card p-4 sm:flex">
        <div className="mb-6 px-2 text-lg font-semibold">CivicAI</div>
        <nav className="flex flex-col gap-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-2 rounded-xl px-3 py-2 text-sm transition",
                  isActive
                    ? "bg-primary text-primary-foreground"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                )
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>

      <main className="flex-1 overflow-y-auto">
        <Outlet />
      </main>
    </div>
  );
}
