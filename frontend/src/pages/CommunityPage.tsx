import { useParams } from "react-router-dom";

export default function CommunityPage() {
  const { communityId } = useParams();
  return (
    <div className="p-6">
      <h1 className="mb-4 text-xl font-semibold">Community: {communityId}</h1>
      <div className="rounded-2xl border border-border bg-card p-6">
        <p className="text-sm text-muted-foreground">Community-scoped issue board</p>
      </div>
    </div>
  );
}
