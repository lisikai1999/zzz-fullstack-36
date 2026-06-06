import json
import time
import sqlite3
from io import BytesIO
from PIL import Image
from ..config import settings
from ..hashing import (
    compute_phash, compute_dhash, compute_block_hashes, hamming_distance,
    compute_rotation_variants, compute_rotation_normalized_hash,
)
from ..hashing.multiscale import compute_multiscale_fingerprints, compare_multiscale
from ..hashing.block_hash import compare_block_hashes
from ..reasoning.detector import analyze_match
from .image_service import lsh_index


def compute_similarity_score(hamming_phash: int, hamming_dhash: int, block_ratio: float) -> float:
    phash_sim = (64 - hamming_phash) / 64.0
    dhash_sim = (64 - hamming_dhash) / 64.0
    return round(0.4 * phash_sim + 0.3 * dhash_sim + 0.3 * block_ratio, 4)


def search(file_bytes: bytes, db: sqlite3.Connection, top_k: int = 10, threshold: int = 10) -> dict:
    start = time.time()

    img = Image.open(BytesIO(file_bytes)).convert("RGB")
    query_phash = compute_phash(img)
    query_dhash = compute_dhash(img)
    query_blocks = compute_block_hashes(img)
    query_ms = compute_multiscale_fingerprints(img)

    # Rotation-normalized hash for canonical matching
    rot_phash, rot_dhash = compute_rotation_normalized_hash(img)

    # Rotation variants for expanded query
    rot_variants = compute_rotation_variants(img)

    # Build diverse query hash set for LSH lookup
    phash_query_set = list(set(
        [query_phash, rot_phash] + rot_variants["phash_variants"] + query_ms["phashes"]
    ))
    dhash_query_set = list(set(
        [query_dhash, rot_dhash] + rot_variants["dhash_variants"] + query_ms["dhashes"]
    ))

    # Multi-probe LSH query with all variants
    candidates_phash = set(lsh_index.query_multi(
        phash_query_set, "phash", db,
        max_candidates=500, num_probes=settings.LSH_NUM_PROBES,
    ))
    candidates_dhash = set(lsh_index.query_multi(
        dhash_query_set, "dhash", db,
        max_candidates=500, num_probes=settings.LSH_NUM_PROBES,
    ))
    candidates = candidates_phash | candidates_dhash

    # Fallback: if LSH returns too few, do linear scan for small libraries
    total_images = db.execute("SELECT COUNT(*) FROM images").fetchone()[0]
    if len(candidates) < 5 and total_images <= 10000:
        rows = db.execute("SELECT image_id FROM fingerprints").fetchall()
        candidates = {r[0] for r in rows}

    total_scanned = len(candidates)
    results = []

    for image_id in candidates:
        fp_row = db.execute(
            "SELECT * FROM fingerprints WHERE image_id = ?", (image_id,)
        ).fetchone()
        if not fp_row:
            continue

        ref_phash = fp_row["phash"]
        ref_dhash = fp_row["dhash"]
        ref_blocks = json.loads(fp_row["block_hashes"])
        ref_ms_phashes = json.loads(fp_row["multiscale_phashes"])
        ref_ms_dhashes = json.loads(fp_row["multiscale_dhashes"])

        # Compute distances using best among all query variants
        dist_p = hamming_distance(query_phash, ref_phash)
        dist_d = hamming_distance(query_dhash, ref_dhash)

        # Also check rotation-normalized distance
        dist_p_rot = hamming_distance(rot_phash, ref_phash)
        dist_d_rot = hamming_distance(rot_dhash, ref_dhash)
        dist_p = min(dist_p, dist_p_rot)
        dist_d = min(dist_d, dist_d_rot)

        # Check rotation variants for even better match
        for vp in rot_variants["phash_variants"]:
            d = hamming_distance(vp, ref_phash)
            if d < dist_p:
                dist_p = d
        for vd in rot_variants["dhash_variants"]:
            d = hamming_distance(vd, ref_dhash)
            if d < dist_d:
                dist_d = d

        # Also check against reference multiscale hashes
        for rmp in ref_ms_phashes:
            d = hamming_distance(query_phash, rmp)
            if d < dist_p:
                dist_p = d
        for rmd in ref_ms_dhashes:
            d = hamming_distance(query_dhash, rmd)
            if d < dist_d:
                dist_d = d

        # Compute block hashes early — they catch crops even when global hash drifts
        block_cmp = compare_block_hashes(query_blocks, ref_blocks)
        block_ratio = block_cmp["match_ratio"]

        # Admit candidate if EITHER:
        # - overall hash distance is within threshold, OR
        # - block-level match indicates meaningful structural overlap (>=30%)
        if min(dist_p, dist_d) > threshold and block_ratio < 0.3:
            continue

        ref_ms = {"phashes": ref_ms_phashes, "dhashes": ref_ms_dhashes, "scales": query_ms["scales"]}
        ms_cmp = compare_multiscale(query_ms, ref_ms)

        reasoning = analyze_match(dist_p, dist_d, block_cmp, ms_cmp)
        score = compute_similarity_score(dist_p, dist_d, block_ratio)

        img_row = db.execute("SELECT * FROM images WHERE id = ?", (image_id,)).fetchone()
        if not img_row:
            continue

        results.append({
            "image_id": image_id,
            "filename": img_row["filename"],
            "original_filename": img_row["original_filename"],
            "thumbnail_url": f"/uploads/{img_row['filename']}",
            "similarity_score": score,
            "hamming_distance_phash": dist_p,
            "hamming_distance_dhash": dist_d,
            "reasoning": {
                "verdict": reasoning.verdict,
                "confidence": reasoning.confidence,
                "explanation": reasoning.explanation,
                "evidence": reasoning.evidence,
            },
        })

    results.sort(key=lambda r: r["similarity_score"], reverse=True)
    results = results[:top_k]

    elapsed = (time.time() - start) * 1000

    # Log search
    top_score = results[0]["similarity_score"] if results else 0.0
    top_verdict = results[0]["reasoning"]["verdict"] if results else None
    db.execute(
        "INSERT INTO search_history (query_filename, results_count, top_score, verdict) VALUES (?, ?, ?, ?)",
        ("query", len(results), top_score, top_verdict),
    )
    db.commit()

    return {
        "query_fingerprint": {
            "phash": query_phash,
            "dhash": query_dhash,
            "block_hashes": query_blocks,
            "multiscale_phashes": query_ms["phashes"],
            "multiscale_dhashes": query_ms["dhashes"],
        },
        "results": results,
        "total_candidates_scanned": total_scanned,
        "search_time_ms": round(elapsed, 2),
    }
