from PIL import Image
from .phash import compute_phash
from .hamming import hamming_distance

DEFAULT_GRID_SIZE = 4


def compute_block_hashes(image: Image.Image, grid_size: int = DEFAULT_GRID_SIZE) -> list[str]:
    w, h = image.size
    block_w = w // grid_size
    block_h = h // grid_size

    hashes = []
    for row in range(grid_size):
        for col in range(grid_size):
            left = col * block_w
            top = row * block_h
            right = left + block_w
            bottom = top + block_h
            block = image.crop((left, top, right, bottom))
            hashes.append(compute_phash(block))

    return hashes


def compare_block_hashes(
    blocks_a: list[str],
    blocks_b: list[str],
    threshold: int = 8,
) -> dict:
    grid_size = int(len(blocks_a) ** 0.5)
    total = min(len(blocks_a), len(blocks_b))

    matched_positions = []
    missing_positions = []
    distances = []

    for i in range(total):
        dist = hamming_distance(blocks_a[i], blocks_b[i])
        distances.append(dist)
        if dist <= threshold:
            matched_positions.append(i)
        else:
            missing_positions.append(i)

    match_ratio = len(matched_positions) / total if total > 0 else 0.0

    # Check if missing blocks are contiguous (edge/border pattern)
    is_edge_pattern = _check_edge_pattern(missing_positions, grid_size)
    is_contiguous = _check_contiguous(missing_positions, grid_size)

    return {
        "match_ratio": match_ratio,
        "matched_positions": matched_positions,
        "missing_positions": missing_positions,
        "distances": distances,
        "is_edge_pattern": is_edge_pattern,
        "is_contiguous": is_contiguous,
        "grid_size": grid_size,
    }


def _check_edge_pattern(positions: list[int], grid_size: int) -> bool:
    if not positions:
        return False
    for pos in positions:
        row = pos // grid_size
        col = pos % grid_size
        if row != 0 and row != grid_size - 1 and col != 0 and col != grid_size - 1:
            return False
    return True


def _check_contiguous(positions: list[int], grid_size: int) -> bool:
    if len(positions) <= 1:
        return True
    rows = set()
    cols = set()
    for pos in positions:
        rows.add(pos // grid_size)
        cols.add(pos % grid_size)
    row_span = max(rows) - min(rows) + 1 if rows else 0
    col_span = max(cols) - min(cols) + 1 if cols else 0
    return len(positions) <= row_span * col_span
