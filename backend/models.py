from pydantic import BaseModel
from typing import Optional


class ImageMeta(BaseModel):
    id: int
    filename: str
    original_filename: str
    file_size: int
    width: int
    height: int
    mime_type: str
    uploaded_at: str


class FingerprintInfo(BaseModel):
    phash: str
    dhash: str
    block_hashes: list[str]
    multiscale_phashes: list[str]
    multiscale_dhashes: list[str]


class ImageDetail(BaseModel):
    image: ImageMeta
    fingerprint: FingerprintInfo


class ReasoningInfo(BaseModel):
    verdict: str
    confidence: float
    explanation: str
    evidence: list[str]


class SearchResult(BaseModel):
    image_id: int
    filename: str
    original_filename: str
    thumbnail_url: str
    similarity_score: float
    hamming_distance_phash: int
    hamming_distance_dhash: int
    reasoning: ReasoningInfo


class SearchResponse(BaseModel):
    query_fingerprint: FingerprintInfo
    results: list[SearchResult]
    total_candidates_scanned: int
    search_time_ms: float


class StatsResponse(BaseModel):
    total_images: int
    total_searches: int
    recent_searches: list[dict]
    verdict_distribution: dict[str, int]


class PaginatedImages(BaseModel):
    items: list[ImageMeta]
    total: int
    page: int
    page_size: int
