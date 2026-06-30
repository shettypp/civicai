export default function MyIssuesPage() {
  return (
    <div className="p-6">
      <h1 className="mb-4 text-xl font-semibold">My Reports</h1>
      <div className="rounded-2xl border border-border bg-card p-6">
        {/* IssueCard list wired in the issue-listing feature milestone */}
        <p className="text-sm text-muted-foreground">Your submitted reports</p>
      </div>
    </div>
  );
}
