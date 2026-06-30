export default function HomeMapPage() {
  return (
    <div className="flex h-full flex-col gap-4 p-6">
      <h1 className="text-xl font-semibold">Nearby Issues</h1>
      <div className="flex-1 rounded-2xl border border-border bg-card">
        {/* Google Maps integration + issue markers wired in the map feature milestone */}
        <div className="flex h-full items-center justify-center text-muted-foreground">
          Map view
        </div>
      </div>
    </div>
  );
}
