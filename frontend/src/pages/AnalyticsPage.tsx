export default function AnalyticsPage() {
  return (
    <div className="p-6">
      <h1 className="mb-4 text-xl font-semibold">Analytics</h1>
      <div className="grid gap-4 md:grid-cols-2">
        <section className="rounded-2xl border border-border bg-card p-5">
          <h2 className="mb-2 font-medium">Issues by Category</h2>
          {/* recharts visualization wired in the analytics feature milestone */}
          <p className="text-sm text-muted-foreground">Chart</p>
        </section>
        <section className="rounded-2xl border border-border bg-card p-5">
          <h2 className="mb-2 font-medium">Ward Trends &amp; AI Insights</h2>
          <p className="text-sm text-muted-foreground">e.g. "Ward 18 had a 27% increase in potholes this month."</p>
        </section>
      </div>
    </div>
  );
}
