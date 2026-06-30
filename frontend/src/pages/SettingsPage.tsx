import { useTheme } from "@/app/ThemeProvider";

export default function SettingsPage() {
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="p-6">
      <h1 className="mb-4 text-xl font-semibold">Settings</h1>
      <div className="flex items-center justify-between rounded-2xl border border-border bg-card p-5">
        <span className="text-sm">Theme</span>
        <button
          onClick={toggleTheme}
          className="rounded-lg border border-border px-3 py-1.5 text-sm hover:bg-muted"
        >
          {theme === "dark" ? "Switch to Light" : "Switch to Dark"}
        </button>
      </div>
    </div>
  );
}
