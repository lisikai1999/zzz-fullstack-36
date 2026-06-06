import os


class Settings:
    DATABASE_PATH: str = os.path.join(os.path.dirname(__file__), "image_search.db")
    UPLOAD_DIR: str = os.path.join(os.path.dirname(__file__), "uploads")

    PHASH_SIZE: int = 32
    PHASH_DCT_SIZE: int = 8
    DHASH_WIDTH: int = 9
    DHASH_HEIGHT: int = 8
    BLOCK_GRID_SIZE: int = 4
    MULTISCALE_FACTORS: list = [1.0, 0.75, 0.5, 0.25]

    LSH_NUM_TABLES: int = 20
    LSH_NUM_BITS: int = 6
    LSH_NUM_PROBES: int = 2
    LSH_SEED: int = 42

    DEFAULT_TOP_K: int = 10
    DEFAULT_THRESHOLD: int = 10

    NEAR_IDENTICAL_THRESHOLD: int = 2
    CROP_BLOCK_RATIO_MIN: float = 0.3
    CROP_BLOCK_RATIO_MAX: float = 0.85
    WATERMARK_OVERALL_THRESHOLD: int = 5


settings = Settings()
