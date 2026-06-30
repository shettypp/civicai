"""
seed_demo.py — populates Firestore with realistic demo data so the app looks alive
immediately after deployment. Run with:

    python seed_demo.py

Creates: 3 wards/communities, 2 authority users, 3 citizen users, 20 issues
(6 resolved / 8 in_progress / 5 reported / 3 flagged as duplicates), plus comments,
notifications, and ai_logs for the seeded issues.

This is intentionally a standalone script (not a FastAPI route) so it can be run once
before a demo without exposing a destructive endpoint in the API surface.
"""
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.core.firebase_init import get_firestore_client  # noqa: E402

CATEGORIES = [
    "pothole", "water_leakage", "garbage_dumping", "broken_streetlight",
    "damaged_infrastructure", "traffic_signal", "road_block", "open_manhole", "drainage",
]
SEVERITIES = ["low", "medium", "high", "critical"]
DEPARTMENTS = {
    "pothole": "Road Maintenance",
    "water_leakage": "Water Supply & Sewerage Board",
    "garbage_dumping": "Solid Waste Management",
    "broken_streetlight": "Electrical & Street Lighting",
    "damaged_infrastructure": "Public Works Department",
    "traffic_signal": "Traffic Police & Signal Control",
    "road_block": "Road Maintenance",
    "open_manhole": "Water Supply & Sewerage Board",
    "drainage": "Stormwater Drainage Department",
}

# Bengaluru-area coordinates for realistic clustering
WARD_CENTERS = {
    "ward_indiranagar": (12.9716, 77.6412),
    "ward_koramangala": (12.9352, 77.6245),
    "ward_whitefield": (12.9698, 77.7500),
}


def jitter(coord: tuple[float, float]) -> dict:
    lat, lng = coord
    return {"lat": lat + random.uniform(-0.01, 0.01), "lng": lng + random.uniform(-0.01, 0.01)}


def run():
    db = get_firestore_client()
    now = datetime.now(timezone.utc)

    print("Seeding communities/wards...")
    ward_ids = list(WARD_CENTERS.keys())
    for ward_id, center in WARD_CENTERS.items():
        db.collection("communities").document(ward_id).set(
            {
                "id": ward_id,
                "name": ward_id.replace("ward_", "").title(),
                "type": "ward",
                "member_ids": [],
                "center": {"lat": center[0], "lng": center[1]},
            }
        )

    print("Seeding authority users...")
    authority_ids = ["authority_anjali", "authority_ravi"]
    for i, aid in enumerate(authority_ids):
        db.collection("users").document(aid).set(
            {
                "uid": aid,
                "name": ["Anjali Mehta", "Ravi Kumar"][i],
                "email": f"{aid}@civicai.demo",
                "role": "authority",
                "ward_id": ward_ids[i % len(ward_ids)],
                "civic_score": 0,
                "created_at": now,
            }
        )

    print("Seeding citizen users...")
    citizen_ids = ["citizen_priya", "citizen_karthik", "citizen_student"]
    for i, cid in enumerate(citizen_ids):
        db.collection("users").document(cid).set(
            {
                "uid": cid,
                "name": ["Priya Sharma", "Karthik Rao", "Sneha Iyer"][i],
                "email": f"{cid}@civicai.demo",
                "role": "citizen",
                "community_id": ward_ids[i % len(ward_ids)],
                "civic_score": random.randint(20, 150),
                "created_at": now,
            }
        )

    print("Seeding issues...")
    status_plan = (
        ["resolved"] * 6
        + ["in_progress"] * 8
        + ["reported"] * 5
        + ["reported"] * 1  # 3 of the "reported" issues will be marked as duplicate clusters below
    )
    random.shuffle(status_plan)

    issue_ids = []
    for i in range(20):
        category = random.choice(CATEGORIES)
        severity = random.choice(SEVERITIES)
        ward_id = ward_ids[i % len(ward_ids)]
        geo = jitter(WARD_CENTERS[ward_id])
        status = status_plan[i]
        created_at = now - timedelta(days=random.randint(0, 20))
        resolved_at = created_at + timedelta(days=random.randint(2, 6)) if status == "resolved" else None

        issue_ref = db.collection("issues").document()
        issue_ids.append(issue_ref.id)

        issue_ref.set(
            {
                "reporter_id": random.choice(citizen_ids),
                "category": category,
                "severity": severity,
                "status": status,
                "description": f"{category.replace('_', ' ').title()} reported near {ward_id.replace('ward_', '').title()}.",
                "ai_summary": {
                    "citizen_summary": f"Your {category.replace('_', ' ')} report has been classified as {severity} priority.",
                    "authority_summary": f"{severity.title()} severity {category.replace('_', ' ')} requiring inspection by {DEPARTMENTS[category]}.",
                },
                "geo": geo,
                "media_urls": ["https://placehold.co/600x400?text=Civic+Issue"],
                "confidence": round(random.uniform(0.75, 0.98), 2),
                "needs_user_confirmation": False,
                "impact_score": {
                    "road_safety": random.randint(40, 95),
                    "environmental_risk": random.randint(20, 80),
                    "traffic_impact": random.randint(30, 90),
                    "population_affected_estimate": random.randint(50, 500),
                    "school_nearby": random.choice([True, False]),
                    "hospital_nearby": random.choice([True, False]),
                    "bus_stop_nearby": random.choice([True, False]),
                    "metro_nearby": random.choice([True, False]),
                    "highway_nearby": random.choice([True, False]),
                    "overall_score": random.randint(40, 95),
                },
                "repair_estimate": {
                    "timeline": [
                        {"day": 1, "title": "Inspection", "description": "Site inspection by ward engineer."},
                        {"day": 2, "title": "Work Order", "description": "Work order issued to maintenance crew."},
                        {"day": 3, "title": "Crew Assigned", "description": "Repair crew assigned and dispatched."},
                        {"day": 4, "title": "Repair", "description": "Repair work executed on site."},
                        {"day": 5, "title": "Verification", "description": "Ward engineer verifies completed repair."},
                    ],
                    "estimated_days": random.randint(3, 7),
                    "estimated_cost_inr": random.randint(5000, 80000),
                },
                "duplicate_of": None,
                "department": DEPARTMENTS[category],
                "confirm_count": random.randint(0, 12),
                "priority_score": round(random.uniform(20, 95), 2),
                "ai_reasoning": {
                    "observations": [
                        f"Detected {category.replace('_', ' ')} in uploaded image",
                        "Cross-referenced with nearby infrastructure data",
                        f"{random.randint(0,4)} similar reports found within 100m",
                    ],
                    "department_routed_to": DEPARTMENTS[category],
                    "decision_notes": f"Routed to {DEPARTMENTS[category]} based on category and observed severity.",
                },
                "ward_id": ward_id,
                "community_id": ward_id,
                "created_at": created_at,
                "updated_at": created_at,
                "resolved_at": resolved_at,
            }
        )

    print("Marking 3 issues as duplicate clusters...")
    for i in range(3):
        primary, dup = issue_ids[i * 2], issue_ids[i * 2 + 1]
        db.collection("issues").document(dup).update({"status": "duplicate_merged", "duplicate_of": primary})

    print("Seeding comments...")
    for issue_id in issue_ids[:8]:
        db.collection("comments").document().set(
            {
                "issue_id": issue_id,
                "user_id": random.choice(citizen_ids),
                "text": random.choice([
                    "Saw this too on my way to work, glad it's been reported.",
                    "This has been an issue for weeks, hope it gets fixed soon.",
                    "Thanks for reporting — upvoted.",
                ]),
                "created_at": now - timedelta(days=random.randint(0, 5)),
            }
        )

    print("Seeding notifications...")
    for cid in citizen_ids:
        db.collection("notifications").document().set(
            {
                "user_id": cid,
                "title": "Your report status changed",
                "body": "Status updated to In Progress",
                "issue_id": random.choice(issue_ids),
                "read": random.choice([True, False]),
                "created_at": now - timedelta(hours=random.randint(1, 48)),
            }
        )

    print("Seeding sample ai_logs...")
    for issue_id in issue_ids[:5]:
        db.collection("ai_logs").document().set(
            {
                "issue_id": issue_id,
                "step": "classification",
                "payload": {"note": "Demo seed log entry"},
                "created_at": now,
            }
        )

    print(f"Done. Seeded {len(issue_ids)} issues, {len(citizen_ids)} citizens, "
          f"{len(authority_ids)} authorities, {len(ward_ids)} wards.")


if __name__ == "__main__":
    run()
