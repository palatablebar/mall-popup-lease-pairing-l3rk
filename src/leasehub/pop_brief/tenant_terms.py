import re
from unicodedata import category, normalize

from .contracts import SearchTerm

SEPARATORS = re.compile(r"[^\W_]+", re.UNICODE)


def surface(source):
    normalized, coordinates = [], []
    base = ""
    origin = 0
    for offset, glyph in enumerate(source):
        if base and not category(glyph).startswith("M"):
            text = normalize("NFKC", base).casefold()
            normalized.append(text)
            coordinates.extend([(origin, offset)] * len(text))
            base = ""
        if not base:
            origin = offset
        base += glyph
    if base:
        tail = normalize("NFKC", base).casefold()
        normalized.append(tail)
        coordinates.extend([(origin, len(source))] * len(tail))
    return "".join(normalized), coordinates


def segments(source):
    text, offsets = surface(source)
    for match in SEPARATORS.finditer(text):
        yield SearchTerm(
            match.group(), offsets[match.start()][0], offsets[match.end() - 1][1]
        )


def distinct(terms):
    unique = {}
    for term in terms:
        unique.setdefault(term.key, term)
    return tuple(unique.values())


def interpret(source):
    atoms = tuple(segments(source))
    phrases = []
    for quote in re.finditer(r'[“"]([^”"]+)[”"]', source):
        key = " ".join(item.key for item in segments(quote[1]))
        if key:
            phrases.append(SearchTerm(key, quote.start(1), quote.end(1), True))
    return distinct((*atoms, *phrases))
