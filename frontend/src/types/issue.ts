export type IssueCategory =
  | "pothole"
  | "water_leakage"
  | "garbage_dumping"
  | "broken_streetlight"
  | "damaged_infrastructure"
  | "traffic_signal"
  | "road_block"
  | "open_manhole"
  | "drainage"
  | "other"
  | "pending_analysis";

export type Severity = "low" | "medium" | "high" | "critical";

export type IssueStatus =
  | "reported"
  | "acknowledged"
  | "in_progress"
  | "resolved"
  | "duplicate_merged";

export interface GeoPoint {
  lat: number;
  lng: number;
}

export interface CommunityImpactScore {
  road_safety: number;
  environmental_risk: number;
  traffic_impact: number;
  population_affected_estimate: number;
  school_nearby: boolean;
  hospital_nearby: boolean;
  bus_stop_nearby: boolean;
  metro_nearby: boolean;
  highway_nearby: boolean;
  overall_score: number;
}

export interface RepairTimelineStage {
  day: number;
  title: string;
  description: string;
}

export interface RepairEstimate {
  timeline: RepairTimelineStage[];
  estimated_days: number;
  estimated_cost_inr: number;
}

export interface AIReasoningTrace {
  observations: string[];
  department_routed_to: string;
  decision_notes: string;
}

export interface AISummaries {
  citizen_summary: string;
  authority_summary: string;
}

export interface Issue {
  id: string;
  reporter_id: string;
  category: IssueCategory;
  severity: Severity;
  status: IssueStatus;
  description: string | null;
  ai_summary: AISummaries | null;
  geo: GeoPoint;
  media_urls: string[];
  confidence: number;
  needs_user_confirmation: boolean;
  impact_score: CommunityImpactScore | null;
  repair_estimate: RepairEstimate | null;
  duplicate_of: string | null;
  confirm_count: number;
  priority_score: number;
  ai_reasoning: AIReasoningTrace | null;
  created_at: string;
  updated_at: string;
  resolved_at: string | null;
}
