def hamming_distance(hash_a: str, hash_b: str) -> int:
    val_a = int(hash_a, 16)
    val_b = int(hash_b, 16)
    xor = val_a ^ val_b
    count = 0
    while xor:
        xor &= xor - 1
        count += 1
    return count


def hamming_distance_int(a: int, b: int) -> int:
    xor = a ^ b
    count = 0
    while xor:
        xor &= xor - 1
        count += 1
    return count
