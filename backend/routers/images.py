from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from fastapi.responses import FileResponse
from ..database import get_db
from ..services import image_service

router = APIRouter(prefix="/api/images", tags=["images"])


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file")

    db = get_db()
    result = image_service.add_image(file_bytes, file.filename or "unknown", file.content_type, db)
    return result


@router.get("")
async def list_images(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    db = get_db()
    return image_service.list_images(page, page_size, db)


@router.get("/{image_id}")
async def get_image(image_id: int):
    db = get_db()
    result = image_service.get_image(image_id, db)
    if not result:
        raise HTTPException(status_code=404, detail="Image not found")
    return result


@router.get("/{image_id}/file")
async def get_image_file(image_id: int):
    """Serve image file with proper headers for canvas cross-origin access."""
    db = get_db()
    row = db.execute("SELECT file_path, mime_type, filename FROM images WHERE id = ?", (image_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Image not found")
    import os
    if not os.path.exists(row["file_path"]):
        raise HTTPException(status_code=404, detail="File missing from disk")
    return FileResponse(
        row["file_path"],
        media_type=row["mime_type"],
        headers={
            "Access-Control-Allow-Origin": "*",
            "Cache-Control": "public, max-age=86400",
        },
    )


@router.delete("/{image_id}")
async def delete_image(image_id: int):
    db = get_db()
    success = image_service.delete_image(image_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Image not found")
    return {"message": "Image deleted", "id": image_id}
