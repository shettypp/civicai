const QUEUES = [
  "Critical Issues",
  "High Priority",
  "Most Upvoted",
  "Oldest Pending",
  "AI Recommended",
  "Needs Immediate Action",
];

export default function AuthorityDashboardPage() {
  return (
    <div className="p-6">
      <h1 className="mb-4 text-xl font-semibold">Authority Command Center</h1>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {QUEUES.map((queue) => (
          <div key={queue} className="rounded-2xl border border-border bg-card p-5">
            <h2 className="mb-1 text-sm font-medium text-muted-foreground">{queue}</h2>
            {/* Priority-score-sorted issue queue wired in the dashboard feature milestone */}
            <p className="text-2xl font-semibold">—</p>
          </div>
        ))}
      </div>
    </div>
  );
}
