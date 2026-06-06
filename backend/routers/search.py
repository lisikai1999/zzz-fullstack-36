from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from ..database import get_db
from ..services import search_service

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("")
async def search_similar(
    file: UploadFile = File(...),
    top_k: int = Query(10, ge=1, le=50),
    threshold: int = Query(10, ge=1, le=32),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file")

    db = get_db()
    results = search_service.search(file_bytes, db, top_k=top_k, threshold=threshold)
    return results


@router.get("/history")
async def search_history(limit: int = Query(20, ge=1, le=100)):
    db = get_db()
    rows = db.execute(
        "SELECT * FROM search_history ORDER BY searched_at DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]
