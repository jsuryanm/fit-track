from collections import Counter
from collections.abc import Sequence


def cohen_kappa(a: Sequence, b: Sequence) -> float:
    """Agreement between two Raters beyond chance (1 = perfect, 0 = chance, <0 = worse than chance)."""
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum(ca[k] * cb[k] for k in ca) / n**2
    return 1.0 if expected == 1.0 else (observed - expected) / (1 - expected)
