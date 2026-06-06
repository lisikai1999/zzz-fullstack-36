from PIL import Image
from .phash import compute_phash
from .dhash import compute_dhash
from .hamming import hamming_distance

SCALES = [1.0, 0.75, 0.5, 0.25]


def compute_multiscale_fingerprints(image: Image.Image) -> dict:
    w, h = image.size
    phashes = []
    dhashes = []

    for scale in SCALES:
        new_w = max(16, int(w * scale))
        new_h = max(16, int(h * scale))
        scaled = image.resize((new_w, new_h), Image.LANCZOS)
        phashes.append(compute_phash(scaled))
        dhashes.append(compute_dhash(scaled))

    return {
        "phashes": phashes,
        "dhashes": dhashes,
        "scales": SCALES,
    }


def compare_multiscale(
    fp_a: dict,
    fp_b: dict,
    threshold: int = 5,
) -> dict:
    best_distance = 64
    best_scale_a = 1.0
    best_scale_b = 1.0
    same_scale_distance = 64

    scales_a = fp_a["scales"]
    scales_b = fp_b["scales"]

    for i, sa in enumerate(scales_a):
        for j, sb in enumerate(scales_b):
            dist_p = hamming_distance(fp_a["phashes"][i], fp_b["phashes"][j])
            dist_d = hamming_distance(fp_a["dhashes"][i], fp_b["dhashes"][j])
            avg_dist = (dist_p + dist_d) / 2.0

            if avg_dist < best_distance:
                best_distance = avg_dist
                best_scale_a = sa
                best_scale_b = sb

            # Track the best same-scale distance
            if abs(sa - sb) < 0.01 and avg_dist < same_scale_distance:
                same_scale_distance = avg_dist

    # Resize is suspected only when:
    # 1. Cross-scale match is good (below threshold)
    # 2. Scales are actually different
    # 3. The cross-scale match is meaningfully better than same-scale match,
    #    proving the images are genuinely at different native resolutions
    is_resize_suspected = False
    scale_ratio = best_scale_a / best_scale_b if best_scale_b > 0 else 1.0

    if (
        best_distance <= threshold
        and abs(scale_ratio - 1.0) > 0.2
        and same_scale_distance > best_distance + 3
    ):
        is_resize_suspected = True

    return {
        "best_distance": best_distance,
        "same_scale_distance": same_scale_distance,
        "best_scale_a": best_scale_a,
        "best_scale_b": best_scale_b,
        "is_resize_suspected": is_resize_suspected,
    }
