"""textkit — small text helpers."""

__all__ = ["normalize_space", "word_count"]


def normalize_space(text: str) -> str:
    """Collapse every run of whitespace into a single space and strip the ends."""
    return " ".join(text.split())


def word_count(text: str) -> int:
    """The number of whitespace-separated words in the text."""
    return len(text.split())
