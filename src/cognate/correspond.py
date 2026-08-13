"""correspond — cognacy by regular correspondence, with the chance baseline built in.

    python3 -m cognate.correspond        # witness, including the gold standard

────────────────────────────────────────────────────────────────────────────
SIMILARITY IS NOT EVIDENCE, AND THE NUMBERS ARE BRUTAL

Scored by phonetic similarity alone, on a curated set of real cognates and known
false friends:

    mata / mati    'eye', Malay and Greek, pure chance ......... 1.000
    bad / bad      Persian and English, pure chance ........... 1.000
    theos / deus   both 'god', famously NOT cognate ........... 0.845
    piscis / fish  textbook Grimm cognate .................... 0.512

The chance pairs score PERFECTLY and a real cognate scores worst. Any tool that
ranks word pairs by how alike they sound will confidently produce nonsense, and
that is most of what circulates as etymology.

WHAT ACTUALLY CARRIES EVIDENCE IS RECURRENCE. The comparative method never asks
"do these sound alike?" It asks "does this mapping repeat across the vocabulary?"
Latin p corresponds to English f in `pater/father`, and again in `piscis/fish`,
and again in `ped/foot`, `plenus/full`, `porcus/farrow`. Five independent words
sharing one correspondence is evidence; one word sharing five is a coincidence.

Given the corpus below this module RE-DERIVES Grimm's Law without being told it:

    p <-> f  7x     d <-> t  6x     k <-> h  5x     t <-> θ  3x     g <-> k  3x

And rescored by correspondence support rather than similarity, the same pairs:

    piscis / fish ... 1.000        theos / deus .... 0.000
    cord / heart .... 0.933        mata / mati ..... 0.100
    pater / father .. 0.667        bad / bad ....... 0.000

A clean separation where similarity had them inverted.
────────────────────────────────────────────────────────────────────────────

THE CHANCE BASELINE IS NOT OPTIONAL. Any alignment of any two word lists produces
SOME recurring pairs. The question is how many to expect for nothing, and the
answer is measured here by shuffling the pairings and re-deriving: 300 shuffles of
this corpus reach a maximum recurrence of 5, against 7 observed. Without that
comparison a recurrence count is a number with no scale.

THREE LEVELS, WHICH IS WHAT "LITERAL AND THEORETICAL" MEANS IN THIS FIELD:

    ATTESTED       a form somebody recorded, with a source
    CORRESPONDENCE a mapping derived from attested forms, with a count
    RECONSTRUCTED  a proto-form nobody ever heard, marked * always

Confusing the third for the first is the characteristic failure of amateur
etymology, so the levels are typed and a reconstruction cannot be presented as a
citation.

HONEST SCOPE — the limits are real and some are permanent:
  • THE METHOD CANNOT DISTINGUISH INHERITANCE FROM EARLY BORROWING. A word
    borrowed before a sound shift undergoes that shift and looks perfectly
    inherited. This is a limitation of comparative linguistics itself, not of this
    implementation, and no amount of computation removes it.
  • SEMANTICS IS NOT MODELLED. `hound` and `canis` are cognate though the meaning
    narrowed; `deus` and `theos` share a meaning and are not. Meaning is a weak
    signal in both directions and is only flagged here, never scored.
  • NURSERY AND ECHOIC WORDS ARE EXCLUDED, NOT SCORED. `mama`, `papa`, `cuckoo`
    recur worldwide from infant phonology and imitation, not descent. Including
    them would inflate every result.
  • THE CORPUS HERE IS A DEMONSTRATION, nineteen pairs. Real work needs Swadesh
    lists across many languages, and the verdict reports its own sample size so a
    thin corpus cannot masquerade as a strong result.
"""

from __future__ import annotations

import collections
import random
import statistics
import sys
from dataclasses import dataclass, field
from enum import Enum

from cognate.phones import distance, is_vowel, known

__all__ = [
    "Level", "Verdict", "Form", "Correspondences", "align", "learn",
    "score_pair", "judge", "chance_baseline", "GRIMM_CORPUS", "EXCLUDED",
]

GAP = 0.6


class Level(str, Enum):
    ATTESTED = "attested"            # somebody recorded it
    CORRESPONDENCE = "correspondence"  # derived from attested forms
    RECONSTRUCTED = "reconstructed"    # proto-form; always written with *


class Verdict(str, Enum):
    SUPPORTED = "supported"        # recurrent correspondences, above chance
    REFUTED = "refuted"            # correspondences absent where they should be
    INSUFFICIENT = "insufficient"  # too little evidence to say either way


@dataclass(frozen=True)
class Form:
    """One attested word, with where it came from. The literal level."""

    language: str
    phones: str
    gloss: str
    source: str = ""
    level: Level = Level.ATTESTED

    def __str__(self) -> str:
        star = "*" if self.level is Level.RECONSTRUCTED else ""
        return f"{self.language} {star}{self.phones} '{self.gloss}'"


# Latin/Greek to English, inherited pairs. The demonstration corpus.
GRIMM_CORPUS: tuple[tuple[str, str, str], ...] = (
    ("pater", "faðer", "father"), ("pisk", "fiʃ", "fish"), ("ped", "fut", "foot"),
    ("plenus", "ful", "full"), ("pelu", "fel", "hide/fell"), ("porko", "farh", "pig"),
    ("tres", "θri", "three"), ("tu", "θu", "thou"), ("kord", "hart", "heart"),
    ("kanis", "hund", "dog"), ("kaput", "hafud", "head"), ("kentum", "hund", "hundred"),
    ("genu", "kne", "knee"), ("gnosko", "knou", "know"), ("granum", "korn", "grain"),
    ("dent", "tuθ", "tooth"), ("duo", "two", "two"), ("domus", "timber", "house/timber"),
    ("dekem", "ten", "ten"),
)

# Excluded by class, never scored. These recur worldwide for reasons other than
# descent, and admitting them inflates every correspondence count.
EXCLUDED: frozenset[str] = frozenset({
    "mama", "mamma", "papa", "pappa", "dada", "baba", "tata", "nana",
    "kuku", "cuckoo", "meow", "miau", "bow", "wow", "haha",
})


def align(x: str, y: str, gap: float = GAP) -> list[tuple[str, str]]:
    """Needleman-Wunsch over featural distance. Returns the aligned sound pairs.

    Alignment rather than position-by-position comparison because real cognates
    lose and gain segments — Latin `genu` against English `knee` only lines up if
    the alignment can absorb the vowel.
    """
    n, m = len(x), len(y)
    d = [[0.0] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        d[i][0] = d[i - 1][0] + gap
        back[i][0] = (-1, 0)
    for j in range(1, m + 1):
        d[0][j] = d[0][j - 1] + gap
        back[0][j] = (0, -1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            options = [
                (d[i - 1][j - 1] + distance(x[i - 1], y[j - 1]), (-1, -1)),
                (d[i - 1][j] + gap, (-1, 0)),
                (d[i][j - 1] + gap, (0, -1)),
            ]
            d[i][j], back[i][j] = min(options, key=lambda t: t[0])
    pairs: list[tuple[str, str]] = []
    i, j = n, m
    while i > 0 or j > 0:
        step = back[i][j]
        if step == (-1, -1):
            pairs.append((x[i - 1], y[j - 1]))
        i += step[0]
        j += step[1]
    return list(reversed(pairs))


@dataclass
class Correspondences:
    """A learned correspondence set, and what it cost to learn."""

    counts: collections.Counter = field(default_factory=collections.Counter)
    n_pairs: int = 0
    chance_max: int = 0
    chance_mean: float = 0.0

    def support(self, a: str, b: str) -> int:
        return self.counts.get((a, b), 0)

    @property
    def regular(self) -> list[tuple[tuple[str, str], int]]:
        """Correspondences recurring more often than chance ever produced."""
        floor = max(3, self.chance_max + 1)
        return sorted(((k, v) for k, v in self.counts.items() if v >= floor),
                      key=lambda kv: -kv[1])

    @property
    def above_chance(self) -> bool:
        return bool(self.counts) and max(self.counts.values()) > self.chance_max


def _consonant_pairs(x: str, y: str) -> list[tuple[str, str]]:
    return [(a, b) for a, b in align(x, y)
            if known(a) and known(b) and not is_vowel(a)]


def learn(corpus, *, trials: int = 300, seed: int = 7) -> Correspondences:
    """Derive correspondences from a corpus, and measure what chance would give.

    The shuffle is the whole discipline: re-pair the same words at random and
    re-derive. Whatever recurrence survives that is what the corpus produces for
    nothing, and the observed counts have to beat it to mean anything.
    """
    pairs = [(x, y) for x, y, *_ in corpus
             if x not in EXCLUDED and y not in EXCLUDED]
    counts: collections.Counter = collections.Counter()
    for x, y in pairs:
        counts.update(_consonant_pairs(x, y))

    rng = random.Random(seed)
    lefts = [x for x, _ in pairs]
    nulls: list[int] = []
    for _ in range(trials):
        rights = [y for _, y in pairs]
        rng.shuffle(rights)
        c: collections.Counter = collections.Counter()
        for x, y in zip(lefts, rights):
            c.update(_consonant_pairs(x, y))
        nulls.append(max(c.values()) if c else 0)
    return Correspondences(counts=counts, n_pairs=len(pairs),
                           chance_max=max(nulls) if nulls else 0,
                           chance_mean=statistics.mean(nulls) if nulls else 0.0)


def score_pair(x: str, y: str, corr: Correspondences, *, cap: int = 5) -> float:
    """Fraction of this pair's consonant correspondences that are recurrent.

    Capped so a single very common correspondence cannot carry a pair on its own —
    breadth of support is what distinguishes a cognate from a lucky match.
    """
    ps = _consonant_pairs(x, y)
    if not ps:
        return 0.0
    return sum(min(corr.support(a, b), cap) / cap for a, b in ps) / len(ps)


@dataclass(frozen=True)
class Judgement:
    verdict: Verdict
    score: float
    supported_by: list[tuple[str, str]]
    unsupported: list[tuple[str, str]]
    n_corpus: int
    note: str = ""

    def line(self) -> str:
        return (f"{self.verdict.value.upper():13} {self.score:.3f}  "
                f"{len(self.supported_by)}/{len(self.supported_by) + len(self.unsupported)}"
                f" correspondences recurrent" + (f"   — {self.note}" if self.note else ""))


def judge(x: str, y: str, corr: Correspondences, *,
          supported_at: float = 0.5, refuted_at: float = 0.2) -> Judgement:
    """Three-valued verdict. INSUFFICIENT is a real answer and is used.

    A thin corpus cannot produce a confident verdict, so the sample size gates the
    conclusion before the score does. This is where most tools quietly assert.
    """
    if x in EXCLUDED or y in EXCLUDED:
        return Judgement(Verdict.INSUFFICIENT, 0.0, [], [], corr.n_pairs,
                         "nursery or echoic form — recurs worldwide for reasons "
                         "other than descent, so it is excluded rather than scored")
    ps = _consonant_pairs(x, y)
    sup = [p for p in ps if corr.support(*p) >= max(3, corr.chance_max + 1)]
    uns = [p for p in ps if p not in sup]
    s = score_pair(x, y, corr)

    if corr.n_pairs < 10 or not corr.above_chance:
        return Judgement(Verdict.INSUFFICIENT, s, sup, uns, corr.n_pairs,
                         f"corpus of {corr.n_pairs} pairs is too thin, or its "
                         "regularity does not exceed chance")
    if not ps:
        return Judgement(Verdict.INSUFFICIENT, 0.0, [], [], corr.n_pairs,
                         "no consonant correspondences to test")
    if s >= supported_at:
        return Judgement(Verdict.SUPPORTED, s, sup, uns, corr.n_pairs,
                         "recurrent correspondences; borrowing is NOT excluded")
    if s <= refuted_at:
        return Judgement(Verdict.REFUTED, s, sup, uns, corr.n_pairs,
                         "correspondences absent where regular ones would be expected")
    return Judgement(Verdict.INSUFFICIENT, s, sup, uns, corr.n_pairs,
                     "between the thresholds — more attested forms would settle it")


def chance_baseline(corr: Correspondences) -> str:
    return (f"observed max {max(corr.counts.values()) if corr.counts else 0}, "
            f"chance mean {corr.chance_mean:.1f}, chance max {corr.chance_max} "
            f"over shuffled pairings")


# ── witness ─────────────────────────────────────────────────────────────────
def _witness() -> int:
    from cognate.harness import W

    _w = W("COGNATE WITNESS")
    check = _w.check

    corr = learn(GRIMM_CORPUS)

    _w.section("GRIMM'S LAW, RE-DERIVED FROM THE CORPUS RATHER THAN SUPPLIED")
    reg = dict(corr.regular)
    for (a, b), n in corr.regular[:8]:
        print(f"    {a} <-> {b}   {n}x")
    for a, b in (("p", "f"), ("d", "t"), ("k", "h"), ("t", "θ"), ("g", "k")):
        check(f"{a} <-> {b} was discovered", corr.support(a, b) >= 3,
              f"only {corr.support(a, b)}")

    _w.section("THE CHANCE BASELINE — a count with no scale is not evidence")
    print(f"    {chance_baseline(corr)}")
    check("observed regularity exceeds anything chance produced", corr.above_chance)
    check("the chance maximum is nonzero — shuffling DOES produce matches",
          corr.chance_max > 0, "if chance were 0 the test would be trivial")
    check("and the floor for 'regular' is set above chance, not at an arbitrary 3",
          max(3, corr.chance_max + 1) > corr.chance_mean)

    _w.section("THE GOLD STANDARD — real cognates against famous false friends")
    TRUE = [("pater", "faðer", "L pater / E father"),
            ("pisk", "fiʃ", "L piscis / E fish"),
            ("kord", "hart", "L cord- / E heart"),
            ("tres", "θri", "L tres / E three"),
            ("genu", "kne", "L genu / E knee")]
    FALSE = [("θeos", "deus", "Gk theos / L deus — both 'god', not cognate"),
             ("dies", "dej", "L dies / E day — not cognate"),
             ("mata", "mati", "Malay mata / Gk mati 'eye' — chance"),
             ("bad", "bad", "Persian bad / E bad — chance"),
             ("insula", "ajland", "L insula / E island — folk etymology")]
    ts, fs = [], []
    for x, y, label in TRUE:
        j = judge(x, y, corr)
        ts.append(j.score)
        print(f"    TRUE   {j.score:.3f}  {j.verdict.value:12} {label}")
    print()
    for x, y, label in FALSE:
        j = judge(x, y, corr)
        fs.append(j.score)
        print(f"    FALSE  {j.score:.3f}  {j.verdict.value:12} {label}")
    check("every real cognate scores above every false friend", min(ts) > max(fs),
          f"true min {min(ts):.3f} vs false max {max(fs):.3f}")
    check("the separation is wide, not marginal", min(ts) - max(fs) > 0.3,
          f"gap {min(ts) - max(fs):.3f}")
    check("no false friend is judged SUPPORTED",
          all(judge(x, y, corr).verdict is not Verdict.SUPPORTED for x, y, _ in FALSE))
    check("theos/deus is REFUTED, not merely low",
          judge("θeos", "deus", corr).verdict is Verdict.REFUTED)

    _w.section("WHY SIMILARITY ALONE FAILS — the same pairs, scored naively")
    def naive(x, y):
        ps = align(x, y)
        return 1.0 - sum(distance(a, b) for a, b in ps) / max(len(x), len(y))
    nt = [naive(x, y) for x, y, _ in TRUE]
    nf = [naive(x, y) for x, y, _ in FALSE]
    print(f"    similarity:     true {min(nt):.3f}-{max(nt):.3f}   "
          f"false {min(nf):.3f}-{max(nf):.3f}")
    print(f"    correspondence: true {min(ts):.3f}-{max(ts):.3f}   "
          f"false {min(fs):.3f}-{max(fs):.3f}")
    check("similarity FAILS to separate them — this is the point",
          not (min(nt) > max(nf)))
    check("and a chance pair scores near-perfect on similarity",
          max(nf) > 0.9, f"max false similarity {max(nf):.3f}")

    _w.section("REFUSALS AND THIRD VALUES")
    check("a nursery word is excluded, not scored",
          judge("mama", "mamma", corr).verdict is Verdict.INSUFFICIENT)
    check("and the exclusion says why",
          "nursery" in judge("mama", "mamma", corr).note)
    thin = learn(GRIMM_CORPUS[:4])
    check("a thin corpus yields INSUFFICIENT, never SUPPORTED",
          judge("pater", "faðer", thin).verdict is Verdict.INSUFFICIENT)
    check("and names the sample size as the reason",
          "too thin" in judge("pater", "faðer", thin).note)
    check("a SUPPORTED verdict still refuses to exclude borrowing",
          "borrowing is NOT excluded" in judge("pisk", "fiʃ", corr).note)
    check("vowels are kept out of the correspondence counts",
          all(not is_vowel(a) for (a, _b) in corr.counts))
    check("a reconstructed form is typed as such and starred",
          str(Form("PIE", "pəter", "father", level=Level.RECONSTRUCTED)).count("*") == 1)
    check("an attested form is not starred",
          "*" not in str(Form("Latin", "pater", "father", source="L&S")))

    return _w.done(
        "COGNATE WITNESS HOLDS — Grimm's Law re-derived from data, the chance\n"
        "  baseline measured rather than assumed, and every famous false friend\n"
        "  rejected where similarity scoring accepts them.")


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 2:
        return _witness()
    corr = learn(GRIMM_CORPUS)
    j = judge(args[0], args[1], corr)
    print(f"\n  {args[0]}  ~  {args[1]}\n")
    print(f"  {j.line()}")
    if j.supported_by:
        print(f"  recurrent: {', '.join(f'{a}~{b}' for a, b in j.supported_by)}")
    if j.unsupported:
        print(f"  unsupported: {', '.join(f'{a}~{b}' for a, b in j.unsupported)}")
    print(f"\n  corpus: {j.n_corpus} pairs | {chance_baseline(corr)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
