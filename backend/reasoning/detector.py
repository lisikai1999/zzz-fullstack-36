from dataclasses import dataclass, field


@dataclass
class DetectionResult:
    verdict: str
    confidence: float
    explanation: str
    evidence: list[str] = field(default_factory=list)


def analyze_match(
    hamming_phash: int,
    hamming_dhash: int,
    block_comparison: dict,
    multiscale_comparison: dict,
) -> DetectionResult:
    # Near-identical copy
    if hamming_phash <= 2 and hamming_dhash <= 2:
        return DetectionResult(
            verdict="near_identical",
            confidence=0.95,
            explanation="图片几乎完全相同，仅有极微小的感知差异。",
            evidence=[
                f"phash_distance: {hamming_phash}",
                f"dhash_distance: {hamming_dhash}",
            ],
        )

    match_ratio = block_comparison.get("match_ratio", 0)
    is_contiguous = block_comparison.get("is_contiguous", False)
    is_edge = block_comparison.get("is_edge_pattern", False)
    missing = block_comparison.get("missing_positions", [])

    # Suspected watermark: overall hash is close but edge/corner blocks differ
    # Check this BEFORE crop to avoid misclassifying watermarks as crops
    overall_close = hamming_phash <= 8 or hamming_dhash <= 8
    if overall_close and is_edge and len(missing) > 0 and match_ratio >= 0.6:
        return DetectionResult(
            verdict="suspected_watermark",
            confidence=0.80,
            explanation=(
                "整体哈希距离较近，但边缘/角落区块存在差异，"
                "疑似添加了水印或边框叠加。"
            ),
            evidence=[
                f"phash_distance: {hamming_phash}",
                f"dhash_distance: {hamming_dhash}",
                f"edge_diff_blocks: {missing}",
                f"block_match_ratio: {match_ratio:.2f}",
            ],
        )

    # Suspected crop: partial contiguous block match
    if 0.25 <= match_ratio <= 0.85 and is_contiguous and len(missing) > 0:
        conf = round(0.55 + match_ratio * 0.35, 2)
        return DetectionResult(
            verdict="suspected_crop",
            confidence=conf,
            explanation=(
                f"区块哈希显示 {match_ratio:.0%} 的部分匹配，缺失区域连续分布，"
                f"疑似为裁剪版本。"
            ),
            evidence=[
                f"block_match_ratio: {match_ratio:.2f}",
                f"missing_blocks: {missing}",
                f"contiguous: {is_contiguous}",
            ],
        )

    # Suspected resize: cross-scale match significantly better than same-scale
    is_resize = multiscale_comparison.get("is_resize_suspected", False)
    best_dist = multiscale_comparison.get("best_distance", 64)
    same_dist = multiscale_comparison.get("same_scale_distance", 64)

    if is_resize and best_dist <= 5:
        scale_a = multiscale_comparison.get("best_scale_a", 1.0)
        scale_b = multiscale_comparison.get("best_scale_b", 1.0)
        return DetectionResult(
            verdict="suspected_resize",
            confidence=0.80,
            explanation=(
                f"跨尺度指纹匹配（查询@{scale_a:.0%} ≈ 库图@{scale_b:.0%}），"
                f"且同尺度距离({same_dist:.0f})明显劣于跨尺度距离({best_dist:.0f})，"
                f"表明图片经过了缩放处理。"
            ),
            evidence=[
                f"best_cross_scale_distance: {best_dist:.1f}",
                f"same_scale_distance: {same_dist:.1f}",
                f"query_scale: {scale_a}",
                f"reference_scale: {scale_b}",
            ],
        )

    # Modified copy (general — covers rotation, compression, minor edits)
    min_dist = min(hamming_phash, hamming_dhash)
    max_dist = max(hamming_phash, hamming_dhash)
    if min_dist <= 10:
        similarity = 1.0 - (min_dist / 64.0)
        # Detect if this might be a rotation case
        rotation_hint = ""
        if hamming_phash <= 6 and hamming_dhash > hamming_phash + 4:
            rotation_hint = "dHash对旋转更敏感，pHash距离较近暗示可能存在轻微旋转。"
        elif hamming_dhash <= 6 and hamming_phash > hamming_dhash + 4:
            rotation_hint = "哈希距离模式暗示可能经过轻微旋转或翻转。"

        explanation = "感知哈希相似，图片为修改副本。"
        if rotation_hint:
            explanation += " " + rotation_hint

        return DetectionResult(
            verdict="modified_copy",
            confidence=round(0.5 + similarity * 0.35, 2),
            explanation=explanation,
            evidence=[
                f"phash_distance: {hamming_phash}",
                f"dhash_distance: {hamming_dhash}",
                f"block_match_ratio: {match_ratio:.2f}",
            ],
        )

    # Low similarity
    return DetectionResult(
        verdict="low_similarity",
        confidence=0.3,
        explanation="检测到一定视觉相似度，但低于侵权判定置信阈值。",
        evidence=[
            f"phash_distance: {hamming_phash}",
            f"dhash_distance: {hamming_dhash}",
            f"block_match_ratio: {match_ratio:.2f}",
        ],
    )
