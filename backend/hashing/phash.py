import numpy as np
from PIL import Image

HASH_SIZE = 8
RESIZE_DIM = 32

_dct_matrix = None


def _get_dct_matrix(n: int) -> np.ndarray:
    global _dct_matrix
    if _dct_matrix is not None and _dct_matrix.shape[0] == n:
        return _dct_matrix
    C = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in range(n):
            if i == 0:
                C[i][j] = 1.0 / np.sqrt(n)
            else:
                C[i][j] = np.sqrt(2.0 / n) * np.cos(np.pi * (2 * j + 1) * i / (2 * n))
    _dct_matrix = C
    return C


def compute_phash(image: Image.Image) -> str:
    img = image.resize((RESIZE_DIM, RESIZE_DIM), Image.LANCZOS).convert("L")
    pixels = np.array(img, dtype=np.float64)

    C = _get_dct_matrix(RESIZE_DIM)
    dct_result = C @ pixels @ C.T

    low_freq = dct_result[:HASH_SIZE, :HASH_SIZE]

    # Exclude DC component for median calculation
    flat = low_freq.flatten()
    median_val = np.median(flat[1:])

    bits = (flat > median_val).astype(int)
    hash_int = 0
    for bit in bits:
        hash_int = (hash_int << 1) | int(bit)

    return f"{hash_int:016x}"
