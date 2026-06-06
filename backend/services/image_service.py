import os
import uuid
import json
import sqlite3
from PIL import Image
from ..config import settings
from ..hashing import (
    compute_phash, compute_dhash, compute_block_hashes,
    compute_rotation_variants, compute_rotation_normalized_hash,
)
from ..hashing.multiscale import compute_multiscale_fingerprints
from ..indexing.lsh import LSHIndex

lsh_index = LSHIndex(
    num_tables=settings.LSH_NUM_TABLES,
    num_bits=settings.LSH_NUM_BITS,
    seed=settings.LSH_SEED,
)


def add_image(file_bytes: bytes, original_filename: str, mime_type: str, db: sqlite3.Connection) -> dict:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    ext = os.path.splitext(original_filename)[1] or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    img = Image.open(file_path).convert("RGB")
    width, height = img.size

    cursor = db.execute(
        """INSERT INTO images (filename, original_filename, file_path, file_size, width, height, mime_type)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (filename, original_filename, file_path, len(file_bytes), width, height, mime_type),
    )
    image_id = cursor.lastrowid

    phash = compute_phash(img)
    dhash = compute_dhash(img)
    block_hashes = compute_block_hashes(img, settings.BLOCK_GRID_SIZE)
    ms_fp = compute_multiscale_fingerprints(img)

    # Rotation-normalized hash for canonical orientation matching
    rot_phash, rot_dhash = compute_rotation_normalized_hash(img)

    # Rotation variants for robust indexing
    rot_variants = compute_rotation_variants(img)

    db.execute(
        """INSERT INTO fingerprints (image_id, phash, dhash, block_hashes, multiscale_phashes, multiscale_dhashes)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            image_id,
            phash,
            dhash,
            json.dumps(block_hashes),
            json.dumps(ms_fp["phashes"]),
            json.dumps(ms_fp["dhashes"]),
        ),
    )

    # Index: primary hashes
    lsh_index.insert(image_id, phash, "phash", db)
    lsh_index.insert(image_id, dhash, "dhash", db)

    # Index: rotation-normalized hash
    lsh_index.insert(image_id, rot_phash, "phash", db)
    lsh_index.insert(image_id, rot_dhash, "dhash", db)

    # Index: rotation variants (unique hashes only to avoid bloating)
    unique_phash_variants = list(set(rot_variants["phash_variants"]) - {phash, rot_phash})
    unique_dhash_variants = list(set(rot_variants["dhash_variants"]) - {dhash, rot_dhash})
    if unique_phash_variants:
        lsh_index.insert_variants(image_id, unique_phash_variants, "phash", db)
    if unique_dhash_variants:
        lsh_index.insert_variants(image_id, unique_dhash_variants, "dhash", db)

    # Index: multiscale hashes (non-primary scales)
    ms_phash_variants = [h for h in ms_fp["phashes"][1:] if h != phash]
    ms_dhash_variants = [h for h in ms_fp["dhashes"][1:] if h != dhash]
    if ms_phash_variants:
        lsh_index.insert_variants(image_id, ms_phash_variants, "phash", db)
    if ms_dhash_variants:
        lsh_index.insert_variants(image_id, ms_dhash_variants, "dhash", db)

    db.commit()

    return {
        "id": image_id,
        "filename": filename,
        "original_filename": original_filename,
        "file_size": len(file_bytes),
        "width": width,
        "height": height,
        "mime_type": mime_type,
        "phash": phash,
        "dhash": dhash,
    }


def delete_image(image_id: int, db: sqlite3.Connection) -> bool:
    row = db.execute("SELECT file_path FROM images WHERE id = ?", (image_id,)).fetchone()
    if not row:
        return False

    lsh_index.remove(image_id, db)
    db.execute("DELETE FROM fingerprints WHERE image_id = ?", (image_id,))
    db.execute("DELETE FROM images WHERE id = ?", (image_id,))
    db.commit()

    if os.path.exists(row["file_path"]):
        os.remove(row["file_path"])

    return True


def get_image(image_id: int, db: sqlite3.Connection) -> dict | None:
    row = db.execute("SELECT * FROM images WHERE id = ?", (image_id,)).fetchone()
    if not row:
        return None
    fp = db.execute("SELECT * FROM fingerprints WHERE image_id = ?", (image_id,)).fetchone()
    return {
        "image": dict(row),
        "fingerprint": {
            "phash": fp["phash"],
            "dhash": fp["dhash"],
            "block_hashes": json.loads(fp["block_hashes"]),
            "multiscale_phashes": json.loads(fp["multiscale_phashes"]),
            "multiscale_dhashes": json.loads(fp["multiscale_dhashes"]),
        } if fp else None,
    }


def list_images(page: int, page_size: int, db: sqlite3.Connection) -> dict:
    total = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    offset = (page - 1) * page_size
    rows = db.execute(
        "SELECT * FROM images ORDER BY uploaded_at DESC LIMIT ? OFFSET ?",
        (page_size, offset),
    ).fetchall()
    return {
        "items": [dict(r) for r in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
