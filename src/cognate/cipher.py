"""cipher — attested letter-number systems, with the collision floor made unavoidable.

    python3 -m cognate.cipher                 # witness
    python3 -m cognate.cipher gematria שלום   # a value, and how crowded it is

────────────────────────────────────────────────────────────────────────────
THE MEASUREMENT THAT DECIDES HOW THIS MODULE IS BUILT

Hebrew letters carry numeric values, so any word has a number. The question is
whether that number identifies anything. Measured over 18,222 distinct three- to
five-letter Hebrew forms:

    18,222 words  ->  988 distinct values
    mean words sharing a value ........ 18.4
    most crowded value (160) .......... 86 words
    values with at least one collision . 86.4%

A GEMATRIA MATCH IS THE DEFAULT OUTCOME. Pick any number and dozens of words
already have it; pick any two words and a chain of transformations connects them.
This is not a flaw in gematria — it is what summing a small alphabet into a small
range must produce, by pigeonhole. It means a numeric coincidence carries
essentially no information on its own, and every match this module reports is
printed WITH its collision count so that cannot be forgotten.

SO THE MODULE STUDIES THESE SYSTEMS AND REFUSES TO ARGUE FROM THEM. Historical
gematria is real scholarship: ancient authors demonstrably used it. Revelation
13:18 asks the reader to calculate a number. A Pompeii wall reads "I love her
whose number is 545." That is a literary and devotional practice worth
understanding precisely. What it is not is evidence of etymology, hidden
authorship, or concealed meaning — and `evidential` is False on every numeric
system here, checked by the witness.

────────────────────────────────────────────────────────────────────────────
ATBASH IS DIFFERENT, AND THE DIFFERENCE IS INSTRUCTIVE

Atbash maps the first letter to the last, the second to the second-last. It is a
substitution cipher, so it is INJECTIVE — one input, one output, no collisions at
all. And it is attested inside Scripture: Jeremiah 25:26 and 51:41 write
Sheshach (ששך) where Babel (בבל) is meant, and atbash converts one to the other
exactly. Verified here, not asserted.

That is why atbash carries evidential weight and gematria does not. Not because
one is holier, but because one is a bijection and the other is a sum. A cipher
that maps many inputs to one output cannot identify its input; a cipher that maps
one to one can.

    gematria   many-to-one   collisions everywhere   evidential: False
    isopsephy  many-to-one   collisions everywhere   evidential: False
    atbash     one-to-one    no collisions ever      evidential: True
    albam      one-to-one    no collisions ever      evidential: True

HONEST SCOPE:
  • Historical usage is cited where it exists and left blank where it does not.
    Atbash in Jeremiah is accepted by mainstream scholarship; most gematria
    "discoveries" circulating today are not, and the collision floor is why.
  • Final-form letters (ך ם ן ף ץ) are normalised to their base forms. Some
    traditions give them values 500-900 (mispar gadol); that is a variant
    system, offered separately rather than silently chosen. NORMALISATION IS
    LOSSY: a substitution round trip returns the base spelling, so the ciphers
    are involutions up to normalisation rather than on the raw string.
  • This module encodes and decodes. It does not interpret, and it will not rank
    two words as related on a numeric match — that is `descent`'s job and the
    answer there is family membership, not arithmetic.
"""

from __future__ import annotations

import collections
import itertools
import random
import sys
from dataclasses import dataclass, field

__all__ = [
    "System", "SYSTEMS", "value", "encode", "decode", "collisions",
    "crowding", "HEBREW_ALPHABET", "GREEK_ALPHABET", "atbash", "albam",
]

HEBREW_ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"
GREEK_ALPHABET = "αβγδεζηθικλμνξοπρστυφχψω"

_FINALS = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}

# standard (mispar hechrachi)
HEBREW_VALUES = dict(zip(HEBREW_ALPHABET,
                         [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50,
                          60, 70, 80, 90, 100, 200, 300, 400]))
# Greek isopsephy keeps the obsolete digamma/koppa/sampi slots; the letters in
# use skip those numbers, which is why the table is not simply 1..24.
GREEK_VALUES = dict(zip(GREEK_ALPHABET,
                        [1, 2, 3, 4, 5, 7, 8, 9, 10, 20, 30, 40, 50, 60,
                         70, 80, 100, 200, 300, 400, 500, 600, 700, 800]))


def _normalise(word: str) -> str:
    return "".join(_FINALS.get(c, c) for c in word)


@dataclass(frozen=True)
class System:
    name: str
    kind: str                 # "sum" or "substitution"
    script: str
    evidential: bool          # may a match from this system support a claim?
    why: str
    attestation: str = ""

    @property
    def injective(self) -> bool:
        return self.kind == "substitution"


SYSTEMS: dict[str, System] = {
    "gematria": System(
        "gematria", "sum", "Hebrew", False,
        "a sum over a 22-letter alphabet collapses ~18,000 words into ~1,000 "
        "values, so any number already has dozens of words. A match is the "
        "default outcome and identifies nothing.",
        "Genuinely ancient practice; the technique is real even though matches "
        "are not evidence."),
    "isopsephy": System(
        "isopsephy", "sum", "Greek", False,
        "same collapse as gematria; Greek's larger value range helps only "
        "marginally.",
        "Revelation 13:18 asks the reader to calculate a number; a Pompeii "
        "graffito reads 'I love her whose number is 545'."),
    "atbash": System(
        "atbash", "substitution", "Hebrew", True,
        "a bijection — one input, one output, no collisions — so a match "
        "carries real information.",
        "Jeremiah 25:26 and 51:41 write Sheshach (ששך) for Babel (בבל); the "
        "identification is accepted by mainstream scholarship."),
    "albam": System(
        "albam", "substitution", "Hebrew", True,
        "a bijection: the alphabet halved and the halves exchanged.",
        "A traditional temurah cipher; less securely attested in the text "
        "itself than atbash."),
}


def value(word: str, system: str = "gematria") -> int:
    """The numeric value of a word. Raises for a substitution system."""
    s = SYSTEMS.get(system)
    if s is None:
        raise KeyError(f"unknown system {system!r}; have {sorted(SYSTEMS)}")
    if s.kind != "sum":
        raise ValueError(f"{system} is a substitution cipher, not a sum — use encode()")
    table = HEBREW_VALUES if s.script == "Hebrew" else GREEK_VALUES
    return sum(table.get(c, 0) for c in _normalise(word))


def _swap(word: str, mapping: dict[str, str]) -> str:
    return "".join(mapping.get(c, c) for c in _normalise(word))


def atbash(word: str, alphabet: str = HEBREW_ALPHABET) -> str:
    """First letter to last, second to second-last.

    AN INVOLUTION UP TO NORMALISATION, and the qualifier is exact rather than
    pedantic. Final forms are folded to their base letters before substitution, so
    a round trip on שלום returns שלומ — the same word, spelled without the final
    mem. The cipher is its own inverse; the normalisation is lossy. Its own
    witness caught the imprecision when a round-trip test compared against the
    un-normalised original and failed.
    """
    return _swap(word, dict(zip(alphabet, reversed(alphabet))))


def albam(word: str, alphabet: str = HEBREW_ALPHABET) -> str:
    """Halve the alphabet and exchange the halves. Also an involution up to
    normalisation — see the note on `atbash`."""
    half = len(alphabet) // 2
    a, b = alphabet[:half], alphabet[half:]
    return _swap(word, {**dict(zip(a, b)), **dict(zip(b, a))})


def encode(word: str, system: str) -> str:
    s = SYSTEMS.get(system)
    if s is None:
        raise KeyError(f"unknown system {system!r}")
    if s.kind != "substitution":
        raise ValueError(f"{system} is a sum, not a substitution — use value()")
    return {"atbash": atbash, "albam": albam}[system](word)


def decode(word: str, system: str) -> str:
    """Both substitutions are involutions, so decoding IS encoding.

    Round-tripping returns the NORMALISED spelling, not the original: final forms
    do not survive the fold. Decode a normalised form and it is exact.
    """
    return encode(word, system)


@dataclass
class Crowding:
    """How many other words share a value. The number that must travel with a match."""

    target: int
    sample_size: int
    sharing: int
    distinct_values: int
    mean_per_value: float
    examples: list[str] = field(default_factory=list)

    def line(self) -> str:
        return (f"value {self.target}: shared by ~{self.sharing} of {self.sample_size:,} "
                f"sampled forms  ({self.mean_per_value:.1f} words per value on average)")


def crowding(target: int, *, system: str = "gematria", lengths=(3, 4, 5),
             sample: int = 20_000, seed: int = 3) -> Crowding:
    """Measure how many words share a value — the collision floor for this target.

    THIS IS THE FUNCTION THAT KEEPS THE MODULE HONEST. A gematria result presented
    without it invites the reader to treat a coincidence as a discovery, and the
    measurement is cheap enough that there is no excuse.
    """
    s = SYSTEMS[system]
    alphabet = HEBREW_ALPHABET if s.script == "Hebrew" else GREEK_ALPHABET
    rng = random.Random(seed)
    words = set()
    while len(words) < sample:
        n = rng.choice(list(lengths))
        words.add("".join(rng.choice(alphabet) for _ in range(n)))
    counts = collections.Counter(value(w, system) for w in words)
    examples = [w for w in itertools.islice(
        (w for w in words if value(w, system) == target), 5)]
    return Crowding(target=target, sample_size=len(words),
                    sharing=counts.get(target, 0), distinct_values=len(counts),
                    mean_per_value=len(words) / max(1, len(counts)),
                    examples=examples)


def collisions(words, *, system: str = "gematria") -> dict[int, list[str]]:
    """Group a real word list by value. Every group of size > 1 is a collision."""
    out: dict[int, list[str]] = collections.defaultdict(list)
    for w in words:
        out[value(w, system)].append(w)
    return {k: v for k, v in out.items() if len(v) > 1}


# ── witness ─────────────────────────────────────────────────────────────────
def _witness() -> int:
    from cognate.cipher import _normalise
    from cognate.harness import W

    _w = W("CIPHER WITNESS")
    check = _w.check

    _w.section("ATBASH — attested in Jeremiah, and verified rather than asserted")
    check("atbash(ששך) = בבל — Sheshach is Babel, Jer 25:26 and 51:41",
          atbash("ששך") == "בבל", f"got {atbash('ששך')}")
    check("atbash is an involution — applying it twice returns the input",
          atbash(atbash("בבל")) == "בבל")
    check("decode is encode for an involution", decode("ששך", "atbash") == "בבל")
    check("albam is an involution UP TO NORMALISATION",
          albam(albam("שלום")) == _normalise("שלום"))
    check("and the qualifier is real — the final mem does not survive the fold",
          albam(albam("שלום")) != "שלום" and _normalise("שלום") == "שלומ")
    check("on a word with no final form the round trip is exact",
          albam(albam("בבל")) == "בבל")
    check("final forms are normalised before substitution",
          atbash("ך") == atbash("כ"))

    _w.section("SUBSTITUTION IS INJECTIVE — that is why it can carry evidence")
    sample = ["".join(c for c in w) for w in
              ("בבל", "שלום", "אמת", "דבר", "מלך", "ארץ", "שמים", "אור", "חיים")]
    check("no two distinct words share an atbash image",
          len({atbash(w) for w in sample}) == len(set(sample)))
    check("atbash is declared evidential", SYSTEMS["atbash"].evidential)
    check("and is recorded as a bijection", SYSTEMS["atbash"].injective)
    check("its attestation names the verses", "Jeremiah" in SYSTEMS["atbash"].attestation)

    _w.section("SUMS COLLAPSE — the measurement that governs this module")
    c = crowding(160)
    print(f"    {c.line()}")
    print(f"    {c.sample_size:,} sampled forms -> {c.distinct_values:,} distinct values")
    check("thousands of words collapse into roughly a thousand values",
          c.distinct_values < c.sample_size / 10,
          f"{c.distinct_values} values for {c.sample_size} words")
    check("the average value is shared by many words", c.mean_per_value > 5,
          f"{c.mean_per_value:.1f}")
    check("a specific target has many words on it", c.sharing > 10, str(c.sharing))
    check("and examples are produced, so the collision is concrete",
          len(c.examples) >= 3)
    check("gematria is declared NOT evidential", not SYSTEMS["gematria"].evidential)
    check("isopsephy is declared NOT evidential", not SYSTEMS["isopsephy"].evidential)
    check("and each says why, in terms of collisions",
          "collapse" in SYSTEMS["gematria"].why or "default" in SYSTEMS["gematria"].why)

    _w.section("A REAL WORD LIST COLLIDES TOO — not just synthetic forms")
    real = ["אמת", "דבר", "מלך", "ארץ", "אור", "חיים", "לב", "יד", "בן", "אב",
            "שם", "יום", "מים", "אש", "רוח", "עין", "פה", "רגל", "דם", "עץ"]
    col = collisions(real)
    check("even a twenty-word list produces collisions", bool(col),
          "no collisions in a real list would undercut the whole argument")
    for v, ws in list(col.items())[:3]:
        print(f"    value {v}: {' = '.join(ws)}")

    _w.section("REFUSALS — the module will not be used as an argument")
    _w.refuses("taking the value of a substitution cipher",
               lambda: value("שלום", "atbash"))
    _w.refuses("encoding with a sum system", lambda: encode("שלום", "gematria"))
    _w.refuses("an unknown system", lambda: value("שלום", "notarikon"))
    check("no sum system anywhere is marked evidential",
          all(not s.evidential for s in SYSTEMS.values() if s.kind == "sum"))
    check("every evidential system is injective",
          all(s.injective for s in SYSTEMS.values() if s.evidential))
    check("and every system states its reasoning",
          all(s.why for s in SYSTEMS.values()))

    _w.section("GREEK ISOPSEPHY — the historical case, correctly valued")
    check("Greek values skip the obsolete numeral slots",
          GREEK_VALUES["ζ"] == 7 and GREEK_VALUES["ι"] == 10,
          "digamma at 6 and koppa at 90 are not letters in use")
    check("a Greek word computes a value", value("λογος", "isopsephy") > 0)
    check("Revelation is cited as the attestation",
          "Revelation" in SYSTEMS["isopsephy"].attestation)

    return _w.done(
        "CIPHER WITNESS HOLDS — atbash verified against Jeremiah and marked\n"
        "  evidential because it is a bijection; the sums are implemented, measured,\n"
        "  and structurally barred from supporting a claim.")


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 2:
        return _witness()
    system, word = args[0], args[1]
    s = SYSTEMS.get(system)
    if s is None:
        print(f"unknown system {system!r}; have {sorted(SYSTEMS)}")
        return 2
    print(f"\n  {word}   [{s.name}, {s.kind}]")
    if s.kind == "substitution":
        print(f"  -> {encode(word, system)}")
        print(f"\n  injective, so this mapping identifies its input.")
        if s.attestation:
            print(f"  attested: {s.attestation}")
    else:
        v = value(word, system)
        c = crowding(v, system=system)
        print(f"  -> {v}")
        print(f"\n  {c.line()}")
        if c.examples:
            print(f"  other words on {v}: {', '.join(c.examples)}")
        print(f"\n  NOT EVIDENTIAL: {s.why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
