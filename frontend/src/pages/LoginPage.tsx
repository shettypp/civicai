export default function LoginPage() {
  return (
    <div className="flex h-screen items-center justify-center bg-background">
      <div className="w-full max-w-sm rounded-2xl border border-border bg-card p-8 shadow-sm">
        <h1 className="mb-2 text-2xl font-semibold text-card-foreground">CivicAI</h1>
        <p className="mb-6 text-sm text-muted-foreground">
          Sign in to report and track civic issues in your community.
        </p>
        {/* Firebase Auth sign-in UI is wired in the auth feature milestone */}
        <button className="w-full rounded-xl bg-primary py-2.5 text-sm font-medium text-primary-foreground transition hover:opacity-90">
          Continue with Google
        </button>
      </div>
    </div>
  );
}
