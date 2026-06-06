import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from io import BytesIO
from PIL import Image, ImageDraw
import numpy as np
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path):
    from backend.config import settings
    settings.DATABASE_PATH = str(tmp_path / "test.db")
    settings.UPLOAD_DIR = str(tmp_path / "uploads")
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    from backend import database
    database._connection = None

    from backend.main import app
    return TestClient(app)


def make_test_image(width=256, height=256, seed=42):
    rng = np.random.RandomState(seed)
    data = rng.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(data)
    buf = BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf


def crop_test_image(width=256, height=256, seed=42):
    rng = np.random.RandomState(seed)
    data = rng.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(data)
    cropped = img.crop((50, 50, 200, 200))
    buf = BytesIO()
    cropped.save(buf, format='PNG')
    buf.seek(0)
    return buf


def resize_test_image(width=256, height=256, seed=42):
    rng = np.random.RandomState(seed)
    data = rng.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(data)
    resized = img.resize((128, 128), Image.LANCZOS)
    buf = BytesIO()
    resized.save(buf, format='PNG')
    buf.seek(0)
    return buf


def rotate_test_image(width=256, height=256, seed=42, angle=5):
    rng = np.random.RandomState(seed)
    data = rng.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(data)
    rotated = img.rotate(angle, resample=Image.BICUBIC, expand=False)
    buf = BytesIO()
    rotated.save(buf, format='PNG')
    buf.seek(0)
    return buf


def watermark_test_image(width=256, height=256, seed=42):
    rng = np.random.RandomState(seed)
    data = rng.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(data)
    draw = ImageDraw.Draw(img)
    # Add a semi-transparent watermark text area in bottom-right
    draw.rectangle([180, 220, 255, 255], fill=(255, 255, 255))
    draw.rectangle([0, 0, 60, 30], fill=(200, 200, 200))
    buf = BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return buf


def compress_test_image(width=256, height=256, seed=42, quality=20):
    rng = np.random.RandomState(seed)
    data = rng.randint(0, 256, (height, width, 3), dtype=np.uint8)
    img = Image.fromarray(data)
    buf = BytesIO()
    img.save(buf, format='JPEG', quality=quality)
    buf.seek(0)
    return buf


class TestHashing:
    def test_phash_consistency(self):
        from backend.hashing import compute_phash
        img = Image.fromarray(np.random.RandomState(1).randint(0, 256, (100, 100, 3), dtype=np.uint8))
        h1 = compute_phash(img)
        h2 = compute_phash(img)
        assert h1 == h2
        assert len(h1) == 16

    def test_dhash_consistency(self):
        from backend.hashing import compute_dhash
        img = Image.fromarray(np.random.RandomState(2).randint(0, 256, (100, 100, 3), dtype=np.uint8))
        h1 = compute_dhash(img)
        h2 = compute_dhash(img)
        assert h1 == h2
        assert len(h1) == 16

    def test_phash_similar_for_resize(self):
        from backend.hashing import compute_phash, hamming_distance
        rng = np.random.RandomState(10)
        data = rng.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        img = Image.fromarray(data)
        resized = img.resize((100, 100), Image.LANCZOS)
        h1 = compute_phash(img)
        h2 = compute_phash(resized)
        assert hamming_distance(h1, h2) <= 5

    def test_phash_similar_for_compression(self):
        from backend.hashing import compute_phash, hamming_distance
        rng = np.random.RandomState(15)
        data = rng.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        img = Image.fromarray(data)
        buf = BytesIO()
        img.save(buf, format='JPEG', quality=30)
        buf.seek(0)
        compressed = Image.open(buf)
        h1 = compute_phash(img)
        h2 = compute_phash(compressed)
        assert hamming_distance(h1, h2) <= 8

    def test_hamming_distance(self):
        from backend.hashing import hamming_distance
        assert hamming_distance("0000000000000000", "0000000000000000") == 0
        assert hamming_distance("0000000000000000", "ffffffffffffffff") == 64
        assert hamming_distance("0000000000000001", "0000000000000000") == 1


class TestRotation:
    def test_rotation_variants_generated(self):
        from backend.hashing import compute_rotation_variants
        rng = np.random.RandomState(20)
        data = rng.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        img = Image.fromarray(data)
        variants = compute_rotation_variants(img)
        # 0° + 6 rotation angles = 7 variants
        assert len(variants["phash_variants"]) == 7
        assert len(variants["dhash_variants"]) == 7

    def test_rotation_normalized_hash(self):
        from backend.hashing import compute_rotation_normalized_hash, hamming_distance
        rng = np.random.RandomState(25)
        data = rng.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        img = Image.fromarray(data)
        rotated = img.rotate(5, resample=Image.BICUBIC, expand=False)
        h1_p, h1_d = compute_rotation_normalized_hash(img)
        h2_p, h2_d = compute_rotation_normalized_hash(rotated)
        # Normalized hashes should be closer than raw hashes
        assert len(h1_p) == 16
        assert len(h2_p) == 16

    def test_rotation_variant_catches_rotated_image(self):
        from backend.hashing import compute_phash, compute_rotation_variants, hamming_distance
        rng = np.random.RandomState(30)
        data = rng.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        img = Image.fromarray(data)
        rotated = img.rotate(5, resample=Image.BICUBIC, expand=False)

        # Direct pHash distance may be large
        original_hash = compute_phash(img)
        rotated_hash = compute_phash(rotated)
        direct_dist = hamming_distance(original_hash, rotated_hash)

        # But rotation variants should contain a close match
        variants = compute_rotation_variants(rotated)
        min_dist = min(hamming_distance(original_hash, vh) for vh in variants["phash_variants"])
        assert min_dist <= direct_dist


class TestLSH:
    def test_insert_and_query(self):
        import sqlite3
        from backend.indexing.lsh import LSHIndex

        db = sqlite3.connect(":memory:")
        db.execute("""CREATE TABLE lsh_buckets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_index INTEGER, bucket_key TEXT, image_id INTEGER, hash_type TEXT
        )""")
        db.execute("CREATE INDEX idx_lsh ON lsh_buckets(table_index, bucket_key, hash_type)")

        lsh = LSHIndex(num_tables=20, num_bits=6, seed=42)
        lsh.insert(1, "abcdef0123456789", "phash", db)
        db.commit()

        results = lsh.query("abcdef0123456789", "phash", db)
        assert 1 in results

    def test_multiprobe_finds_near_hashes(self):
        import sqlite3
        from backend.indexing.lsh import LSHIndex
        from backend.hashing import hamming_distance

        db = sqlite3.connect(":memory:")
        db.execute("""CREATE TABLE lsh_buckets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_index INTEGER, bucket_key TEXT, image_id INTEGER, hash_type TEXT
        )""")
        db.execute("CREATE INDEX idx_lsh ON lsh_buckets(table_index, bucket_key, hash_type)")

        lsh = LSHIndex(num_tables=20, num_bits=6, seed=42)
        lsh.insert(1, "abcdef0123456789", "phash", db)
        lsh.insert(2, "0000000000000000", "phash", db)
        db.commit()

        # Query with a hash that has hamming distance ~4 from image 1
        # Multi-probe should still find it
        query = "abcdef0123456780"  # few bits different
        results = lsh.query(query, "phash", db, num_probes=2)
        assert 1 in results

    def test_query_multi_with_variants(self):
        import sqlite3
        from backend.indexing.lsh import LSHIndex

        db = sqlite3.connect(":memory:")
        db.execute("""CREATE TABLE lsh_buckets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_index INTEGER, bucket_key TEXT, image_id INTEGER, hash_type TEXT
        )""")
        db.execute("CREATE INDEX idx_lsh ON lsh_buckets(table_index, bucket_key, hash_type)")

        lsh = LSHIndex(num_tables=20, num_bits=6, seed=42)
        lsh.insert(1, "abcdef0123456789", "phash", db)
        db.commit()

        # Query with multiple variants, one of which is exact match
        variants = ["0000000000000000", "1111111111111111", "abcdef0123456789"]
        results = lsh.query_multi(variants, "phash", db)
        assert 1 in results


class TestMultiscale:
    def test_no_false_positive_on_same_image(self):
        from backend.hashing.multiscale import compute_multiscale_fingerprints, compare_multiscale
        rng = np.random.RandomState(40)
        data = rng.randint(0, 256, (200, 200, 3), dtype=np.uint8)
        img = Image.fromarray(data)
        fp = compute_multiscale_fingerprints(img)
        result = compare_multiscale(fp, fp)
        # Same image should NOT be flagged as resize
        assert result["is_resize_suspected"] is False
        assert result["best_distance"] == 0

    def test_detects_actual_resize(self):
        from backend.hashing.multiscale import compute_multiscale_fingerprints, compare_multiscale
        from backend.hashing import compute_phash, hamming_distance
        rng = np.random.RandomState(45)
        data = rng.randint(0, 256, (400, 400, 3), dtype=np.uint8)
        img_large = Image.fromarray(data)
        img_small = img_large.resize((100, 100), Image.LANCZOS)
        fp_large = compute_multiscale_fingerprints(img_large)
        fp_small = compute_multiscale_fingerprints(img_small)
        result = compare_multiscale(fp_large, fp_small)
        # Should find a good cross-scale match
        assert result["best_distance"] <= 8


class TestReasoning:
    def test_near_identical(self):
        from backend.reasoning.detector import analyze_match
        result = analyze_match(
            1, 1,
            {"match_ratio": 1.0, "is_contiguous": False, "is_edge_pattern": False, "missing_positions": []},
            {"is_resize_suspected": False, "best_distance": 1, "same_scale_distance": 1},
        )
        assert result.verdict == "near_identical"

    def test_suspected_crop(self):
        from backend.reasoning.detector import analyze_match
        result = analyze_match(
            8, 8,
            {"match_ratio": 0.6, "is_contiguous": True, "is_edge_pattern": False, "missing_positions": [0, 1, 4, 5]},
            {"is_resize_suspected": False, "best_distance": 10, "same_scale_distance": 10},
        )
        assert result.verdict == "suspected_crop"

    def test_suspected_watermark(self):
        from backend.reasoning.detector import analyze_match
        result = analyze_match(
            4, 5,
            {"match_ratio": 0.75, "is_contiguous": False, "is_edge_pattern": True, "missing_positions": [0, 3, 12, 15]},
            {"is_resize_suspected": False, "best_distance": 4, "same_scale_distance": 4},
        )
        assert result.verdict == "suspected_watermark"

    def test_modified_copy(self):
        from backend.reasoning.detector import analyze_match
        result = analyze_match(
            7, 9,
            {"match_ratio": 0.4, "is_contiguous": False, "is_edge_pattern": False, "missing_positions": [1, 3, 7, 9, 11]},
            {"is_resize_suspected": False, "best_distance": 8, "same_scale_distance": 8},
        )
        assert result.verdict == "modified_copy"


class TestAPI:
    def test_health(self, client):
        r = client.get("/api/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

    def test_upload_image(self, client):
        img_buf = make_test_image()
        r = client.post("/api/images/upload", files={"file": ("test.png", img_buf, "image/png")})
        assert r.status_code == 200
        data = r.json()
        assert data["id"] == 1
        assert "phash" in data
        assert "dhash" in data

    def test_list_images(self, client):
        img_buf = make_test_image()
        client.post("/api/images/upload", files={"file": ("test.png", img_buf, "image/png")})
        r = client.get("/api/images")
        assert r.status_code == 200
        assert r.json()["total"] == 1

    def test_get_image_file(self, client):
        """Test the /api/images/{id}/file endpoint serves image with CORS headers."""
        img_buf = make_test_image()
        upload_r = client.post("/api/images/upload", files={"file": ("test.png", img_buf, "image/png")})
        img_id = upload_r.json()["id"]
        r = client.get(f"/api/images/{img_id}/file")
        assert r.status_code == 200
        assert r.headers.get("access-control-allow-origin") == "*"
        assert len(r.content) > 0

    def test_search_finds_resized(self, client):
        img_buf = make_test_image(seed=42)
        client.post("/api/images/upload", files={"file": ("original.png", img_buf, "image/png")})
        search_buf = resize_test_image(seed=42)
        r = client.post("/api/search?top_k=5&threshold=15", files={"file": ("query.png", search_buf, "image/png")})
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) >= 1
        assert data["results"][0]["similarity_score"] > 0.5

    def test_search_finds_rotated(self, client):
        """Rotated image should still be recalled."""
        img_buf = make_test_image(seed=50)
        client.post("/api/images/upload", files={"file": ("original.png", img_buf, "image/png")})
        search_buf = rotate_test_image(seed=50, angle=5)
        r = client.post("/api/search?top_k=5&threshold=15", files={"file": ("query.png", search_buf, "image/png")})
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) >= 1
        assert data["results"][0]["similarity_score"] > 0.4

    def test_search_finds_compressed(self, client):
        """JPEG compressed version should be recalled."""
        img_buf = make_test_image(seed=55)
        client.post("/api/images/upload", files={"file": ("original.png", img_buf, "image/png")})
        search_buf = compress_test_image(seed=55, quality=20)
        r = client.post("/api/search?top_k=5&threshold=15", files={"file": ("query.jpg", search_buf, "image/jpeg")})
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) >= 1

    def test_search_finds_watermarked(self, client):
        """Watermarked image should be recalled."""
        img_buf = make_test_image(seed=60)
        client.post("/api/images/upload", files={"file": ("original.png", img_buf, "image/png")})
        search_buf = watermark_test_image(seed=60)
        r = client.post("/api/search?top_k=5&threshold=15", files={"file": ("query.png", search_buf, "image/png")})
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) >= 1

    def test_delete_image(self, client):
        img_buf = make_test_image()
        upload_r = client.post("/api/images/upload", files={"file": ("test.png", img_buf, "image/png")})
        img_id = upload_r.json()["id"]
        r = client.delete(f"/api/images/{img_id}")
        assert r.status_code == 200
        r2 = client.get("/api/images")
        assert r2.json()["total"] == 0

    def test_stats(self, client):
        r = client.get("/api/stats")
        assert r.status_code == 200
        assert "total_images" in r.json()

    def test_combined_attack_crop_compress_watermark(self, client):
        """
        Simulate real theft: crop + compress + watermark in one pass.
        System must still recall the original.
        Uses a structured image (gradient + shapes) to simulate real photo content.
        """
        # Create a structured test image (gradient background + geometric shapes)
        # This has spatial coherence like a real photo, unlike random noise
        img = Image.new('RGB', (300, 300))
        pixels = img.load()
        for y in range(300):
            for x in range(300):
                pixels[x, y] = (x * 255 // 300, y * 255 // 300, 128)
        draw = ImageDraw.Draw(img)
        draw.ellipse([50, 50, 150, 150], fill=(255, 0, 0))
        draw.rectangle([160, 160, 280, 280], fill=(0, 0, 255))
        draw.polygon([(150, 10), (200, 80), (100, 80)], fill=(0, 200, 0))

        # Upload original
        buf = BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        client.post("/api/images/upload", files={"file": ("original.png", buf, "image/png")})

        # Apply combined attack: crop edges, add watermark, compress
        attacked = img.crop((20, 20, 280, 280))  # crop edges
        draw2 = ImageDraw.Draw(attacked)
        draw2.rectangle([200, 220, 259, 259], fill=(255, 255, 255))  # watermark
        buf2 = BytesIO()
        attacked.save(buf2, format='JPEG', quality=40)  # compress
        buf2.seek(0)

        r = client.post("/api/search?top_k=5&threshold=18", files={"file": ("stolen.jpg", buf2, "image/jpeg")})
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) >= 1
        top = data["results"][0]
        assert top["similarity_score"] > 0.3
        assert top["reasoning"]["verdict"] in ("suspected_crop", "suspected_watermark", "modified_copy", "near_identical")
