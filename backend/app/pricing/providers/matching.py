"""The listing matching rule and the consistency check of ADR-003 (decision 1).

Pure functions without network access, so that they can be unit-tested. They follow the
price source spike (spikes/price-source/ebay_spike.py), which validated them on real data.
"""

import re
import statistics
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

# Title words that point to several models, used or modified models, parts, or special
# editions. A word is not excluded when the model's own keyword requires it.
EXCLUDED_WORDS = (
    "lot",
    "lots",
    "bundle",
    "set of",
    "x2",
    "x3",
    "loose",
    "damaged",
    "open box",
    "custom",
    "repaint",
    "wheel swap",
    "swap",
    "decal",
    "sticker",
    "replica",
    "chase",
    "treasure hunt",
    "sth",
    "rlc",
    "convention",
    "error",
    "sample",
    "prototype",
)
MIN_SAMPLE_SIZE = 5
MAX_SPREAD = Decimal("2.0")
CENT = Decimal("0.01")


@dataclass(frozen=True)
class Keyword:
    """A parsed search keyword: the eBay query and the words a listing title must (not) have."""

    query: str
    required: tuple[frozenset[str], ...]
    forbidden: tuple[str, ...]


def normalise(text: str) -> list[str]:
    """Lower case; drop hyphens and apostrophes inside words; other punctuation is a space."""
    text = re.sub(r"(?<=\w)['‘’-](?=\w)", "", text.lower())
    return re.sub(r"[^a-z0-9]+", " ", text).split()


def parse_keyword(keyword: str) -> Keyword:
    """`word` is required, `(a,b)` needs one of the words, `-word` is forbidden (not sent)."""
    required: list[frozenset[str]] = []
    forbidden: list[str] = []
    query: list[str] = []
    for match in re.finditer(r"\(([^)]*)\)|(\S+)", keyword):
        group, word = match.group(1), match.group(2)
        if word and word.startswith("-"):
            forbidden.append(" ".join(normalise(word[1:])))
            continue
        alternatives = group.split(",") if group is not None else [word]
        words = frozenset(" ".join(normalise(a)) for a in alternatives if normalise(a))
        if not words:
            continue
        required.append(words)
        query.append(f"({','.join(a.strip() for a in alternatives)})" if group else word)
    return Keyword(" ".join(query), tuple(required), tuple(forbidden))


def title_matches(title: str, keyword: Keyword) -> bool:
    words = " " + " ".join(normalise(title)) + " "
    keyword_words = {word for group in keyword.required for word in group}
    excluded = [w for w in EXCLUDED_WORDS if w not in keyword_words] + list(keyword.forbidden)
    if any(f" {word} " in words for word in excluded):
        return False
    return all(any(f" {word} " in words for word in group) for group in keyword.required)


def consistent_median(prices: list[Decimal]) -> Decimal | None:
    """The median price, or None if there are fewer than 5 prices or p75/p25 is above 2.0."""
    if len(prices) < MIN_SAMPLE_SIZE:
        return None
    ordered = sorted(prices)
    p25, _, p75 = statistics.quantiles(ordered, n=4)
    if p25 <= 0 or Decimal(p75) / Decimal(p25) > MAX_SPREAD:
        return None
    return Decimal(statistics.median(ordered)).quantize(CENT, rounding=ROUND_HALF_UP)
