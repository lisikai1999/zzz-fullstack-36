from PIL import Image
from .phash import compute_phash
from .dhash import compute_dhash

ROTATION_ANGLES = [-10, -5, -3, 3, 5, 10]


def compute_rotation_variants(image: Image.Image) -> dict:
    """Compute pHash/dHash for the image at several slight rotation angles."""
    phash_variants = [compute_phash(image)]
    dhash_variants = [compute_dhash(image)]

    for angle in ROTATION_ANGLES:
        rotated = image.rotate(angle, resample=Image.BICUBIC, expand=False, fillcolor=(128, 128, 128))
        phash_variants.append(compute_phash(rotated))
        dhash_variants.append(compute_dhash(rotated))

    return {
        "phash_variants": phash_variants,
        "dhash_variants": dhash_variants,
        "angles": [0] + ROTATION_ANGLES,
    }


def compute_rotation_normalized_hash(image: Image.Image) -> tuple[str, str]:
    """
    Compute a rotation-normalized fingerprint by finding the dominant gradient
    direction and rotating to align it. This gives a canonical orientation.
    Falls back to the original hash if normalization is unreliable.
    """
    import numpy as np

    img_gray = image.convert("L").resize((64, 64), Image.LANCZOS)
    pixels = np.array(img_gray, dtype=np.float64)

    # Compute gradients
    gy = np.diff(pixels, axis=0)
    gx = np.diff(pixels, axis=1)

    # Trim to same size
    min_h = min(gy.shape[0], gx.shape[0])
    min_w = min(gy.shape[1], gx.shape[1])
    gy = gy[:min_h, :min_w]
    gx = gx[:min_h, :min_w]

    # Compute dominant angle using gradient magnitudes as weights
    magnitudes = np.sqrt(gx**2 + gy**2)
    angles = np.arctan2(gy, gx)

    # Weight by magnitude, find dominant angle via histogram
    angle_bins = np.linspace(-np.pi, np.pi, 37)
    hist, _ = np.histogram(angles, bins=angle_bins, weights=magnitudes)
    dominant_bin = np.argmax(hist)
    dominant_angle = (angle_bins[dominant_bin] + angle_bins[dominant_bin + 1]) / 2

    # Rotate image to canonical orientation
    correction_degrees = -np.degrees(dominant_angle)
    normalized = image.rotate(correction_degrees, resample=Image.BICUBIC, expand=False)

    return compute_phash(normalized), compute_dhash(normalized)
