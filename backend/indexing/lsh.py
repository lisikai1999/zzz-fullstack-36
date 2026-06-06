import numpy as np
import sqlite3
from itertools import combinations


class LSHIndex:
    def __init__(
        self,
        num_tables: int = 20,
        num_bits: int = 6,
        hash_dim: int = 64,
        seed: int = 42,
    ):
        self.num_tables = num_tables
        self.num_bits = num_bits
        self.hash_dim = hash_dim
        self.seed = seed
        self.hyperplanes = self._generate_hyperplanes()

    def _generate_hyperplanes(self) -> np.ndarray:
        rng = np.random.RandomState(self.seed)
        return rng.choice(
            [-1, 1], size=(self.num_tables, self.num_bits, self.hash_dim)
        ).astype(np.float64)

    def hash_to_vector(self, hash_hex: str) -> np.ndarray:
        val = int(hash_hex, 16)
        bits = []
        for i in range(self.hash_dim - 1, -1, -1):
            bits.append(1.0 if (val >> i) & 1 else -1.0)
        return np.array(bits, dtype=np.float64)

    def compute_bucket_key(self, vector: np.ndarray, table_idx: int) -> str:
        projections = self.hyperplanes[table_idx] @ vector
        bits = (projections >= 0).astype(int)
        return "".join(map(str, bits))

    def _flip_bit(self, key: str, pos: int) -> str:
        bits = list(key)
        bits[pos] = '0' if bits[pos] == '1' else '1'
        return "".join(bits)

    def _get_probe_keys(self, key: str, num_probes: int = 2) -> list[str]:
        """Generate neighboring bucket keys by flipping up to num_probes bits."""
        keys = [key]
        for r in range(1, num_probes + 1):
            for positions in combinations(range(len(key)), r):
                flipped = key
                for pos in positions:
                    flipped = self._flip_bit(flipped, pos)
                keys.append(flipped)
        return keys

    def insert(self, image_id: int, hash_hex: str, hash_type: str, db: sqlite3.Connection):
        vector = self.hash_to_vector(hash_hex)
        rows = []
        for table_idx in range(self.num_tables):
            bucket_key = self.compute_bucket_key(vector, table_idx)
            rows.append((table_idx, bucket_key, image_id, hash_type))

        db.executemany(
            "INSERT INTO lsh_buckets (table_index, bucket_key, image_id, hash_type) VALUES (?, ?, ?, ?)",
            rows,
        )

    def insert_variants(self, image_id: int, hash_variants: list[str], hash_type: str, db: sqlite3.Connection):
        """Index multiple hash variants for the same image (rotation/scale variants)."""
        rows = []
        for hash_hex in hash_variants:
            vector = self.hash_to_vector(hash_hex)
            for table_idx in range(self.num_tables):
                bucket_key = self.compute_bucket_key(vector, table_idx)
                rows.append((table_idx, bucket_key, image_id, hash_type))
        db.executemany(
            "INSERT INTO lsh_buckets (table_index, bucket_key, image_id, hash_type) VALUES (?, ?, ?, ?)",
            rows,
        )

    def remove(self, image_id: int, db: sqlite3.Connection):
        db.execute("DELETE FROM lsh_buckets WHERE image_id = ?", (image_id,))

    def query(
        self,
        hash_hex: str,
        hash_type: str,
        db: sqlite3.Connection,
        max_candidates: int = 500,
        num_probes: int = 2,
    ) -> list[int]:
        """Multi-probe LSH query: check the exact bucket + neighboring buckets."""
        vector = self.hash_to_vector(hash_hex)
        candidate_set: set[int] = set()

        for table_idx in range(self.num_tables):
            bucket_key = self.compute_bucket_key(vector, table_idx)
            probe_keys = self._get_probe_keys(bucket_key, num_probes)

            placeholders = ",".join(["?"] * len(probe_keys))
            params = [table_idx] + probe_keys + [hash_type]
            cursor = db.execute(
                f"SELECT DISTINCT image_id FROM lsh_buckets "
                f"WHERE table_index = ? AND bucket_key IN ({placeholders}) AND hash_type = ?",
                params,
            )
            for row in cursor:
                candidate_set.add(row[0])
                if len(candidate_set) >= max_candidates:
                    return list(candidate_set)

        return list(candidate_set)

    def query_multi(
        self,
        hash_variants: list[str],
        hash_type: str,
        db: sqlite3.Connection,
        max_candidates: int = 500,
        num_probes: int = 2,
    ) -> list[int]:
        """Query with multiple hash variants (e.g., rotated versions of query)."""
        candidate_set: set[int] = set()
        for hash_hex in hash_variants:
            results = self.query(hash_hex, hash_type, db, max_candidates - len(candidate_set), num_probes)
            candidate_set.update(results)
            if len(candidate_set) >= max_candidates:
                break
        return list(candidate_set)
