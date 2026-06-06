from fastapi import APIRouter
from ..database import get_db

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("")
async def get_stats():
    db = get_db()
    total_images = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    total_searches = db.execute("SELECT COUNT(*) FROM search_history").fetchone()[0]

    recent = db.execute(
        "SELECT * FROM search_history ORDER BY searched_at DESC LIMIT 10"
    ).fetchall()

    verdicts = db.execute(
        "SELECT verdict, COUNT(*) as cnt FROM search_history WHERE verdict IS NOT NULL GROUP BY verdict"
    ).fetchall()

    return {
        "total_images": total_images,
        "total_searches": total_searches,
        "recent_searches": [dict(r) for r in recent],
        "verdict_distribution": {r["verdict"]: r["cnt"] for r in verdicts},
    }


@router.get("/distribution")
async def get_distribution():
    db = get_db()
    rows = db.execute(
        "SELECT top_score FROM search_history WHERE top_score IS NOT NULL"
    ).fetchall()
    scores = [r["top_score"] for r in rows]

    buckets = {"0.0-0.2": 0, "0.2-0.4": 0, "0.4-0.6": 0, "0.6-0.8": 0, "0.8-1.0": 0}
    for s in scores:
        if s < 0.2:
            buckets["0.0-0.2"] += 1
        elif s < 0.4:
            buckets["0.2-0.4"] += 1
        elif s < 0.6:
            buckets["0.4-0.6"] += 1
        elif s < 0.8:
            buckets["0.6-0.8"] += 1
        else:
            buckets["0.8-1.0"] += 1

    return {"score_distribution": buckets, "total_samples": len(scores)}
