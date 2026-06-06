import numpy as np
from PIL import Image


def compute_dhash(image: Image.Image) -> str:
    img = image.resize((9, 8), Image.LANCZOS).convert("L")
    pixels = np.array(img, dtype=np.int32)

    # Compare adjacent columns: pixel[col] > pixel[col+1]
    diff = pixels[:, :-1] > pixels[:, 1:]

    bits = diff.flatten()
    hash_int = 0
    for bit in bits:
        hash_int = (hash_int << 1) | int(bit)

    return f"{hash_int:016x}"
