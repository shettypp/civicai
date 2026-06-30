import { useParams } from "react-router-dom";

export default function IssueDetailPage() {
  const { issueId } = useParams();

  return (
    <div className="mx-auto max-w-3xl space-y-4 p-6">
      <h1 className="text-xl font-semibold">Issue Detail</h1>
      <p className="text-sm text-muted-foreground">Issue ID: {issueId}</p>

      <div className="grid gap-4 md:grid-cols-2">
        <section className="rounded-2xl border border-border bg-card p-5">
          <h2 className="mb-2 font-medium">AI Reasoning</h2>
          {/* Observation checklist + severity/impact/department/repair decision chain
              wired in the issue-detail feature milestone */}
          <p className="text-sm text-muted-foreground">Reasoning trace</p>
        </section>

        <section className="rounded-2xl border border-border bg-card p-5">
          <h2 className="mb-2 font-medium">Community Impact Score</h2>
          <p className="text-sm text-muted-foreground">Impact breakdown</p>
        </section>

        <section className="rounded-2xl border border-border bg-card p-5">
          <h2 className="mb-2 font-medium">Repair Workflow</h2>
          <p className="text-sm text-muted-foreground">Timeline stages</p>
        </section>

        <section className="rounded-2xl border border-border bg-card p-5">
          <h2 className="mb-2 font-medium">Generated Complaint</h2>
          <p className="text-sm text-muted-foreground">Formal complaint / email / social post</p>
        </section>
      </div>
    </div>
  );
}
