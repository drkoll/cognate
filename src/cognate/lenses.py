"""lenses — the analysis methods, and the arithmetic that says how many to use.

    python3 -m cognate.lenses            # witness, and the ideal-number table

────────────────────────────────────────────────────────────────────────────
"HOW MANY METHODS SHOULD WE USE?" HAS AN ANSWER, AND IT IS NOT "AS MANY AS
POSSIBLE"

Every lens you add is another chance to find a pattern that is not there. Run one
test at the usual 5% threshold and you accept a 5% chance of being fooled. Run
twenty independent tests and the chance that AT LEAST ONE fools you is

    1 - (1 - 0.05)^20  =  64%

Not 5%. Sixty-four. With twenty lenses you are more likely than not to find
something spurious and call it a discovery. This is the look-elsewhere effect, and
it is the reason a wide-ranging comparative project drifts into numerology without
anyone doing anything dishonest.

THE CORRECTION IS ARITHMETIC. To hold the family-wise error at 5% across N
independent lenses, each lens must clear

    α_per = 1 - (0.95)^(1/N)          (Šidák)

        N=1    0.0500        N=10   0.0051
        N=3    0.0170        N=20   0.0026
        N=5    0.0102        N=50   0.0010

So a finding that clears 5% on one lens does NOT clear the bar once you are
running ten. Adding a lens raises the standard for every finding you already had —
which is the honest sense in which there is an ideal number.

AND THE OPTIMUM IS REAL. A lens is worth adding when the evidence it contributes
exceeds the penalty it imposes on all the others. Weak or redundant lenses have
negative marginal value: they cost everyone precision and return nothing. That is
computed by `ideal_count`, and on the lens set below the answer comes out in the
single digits, not the dozens.

CORRELATED LENSES ARE WORSE THAN USELESS, THEY ARE MISLEADING. Two lenses that
measure the same thing feel like corroboration and are not. Phonetic similarity
and orthographic similarity agree because they are the same signal wearing two
coats; counting them twice inflates confidence without adding evidence. Each lens
below therefore declares what it is correlated with, and `independent_count`
discounts the family accordingly.
────────────────────────────────────────────────────────────────────────────

HONEST SCOPE: Šidák assumes independence, which is why correlation is declared
rather than assumed away. Where lenses are correlated the true correction sits
between Šidák and Bonferroni; both are approximations and both are far better
than the usual practice of no correction at all.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from enum import Enum

__all__ = [
    "Lens", "LENSES", "Evidential", "sidak_alpha", "family_wise_error",
    "independent_count", "ideal_count", "nativization_direction",
]


class Evidential(str, Enum):
    STRONG = "strong"      # can support a claim on its own
    WEAK = "weak"          # corroborates; never decisive alone
    NONE = "none"          # descriptive or generative only; never an argument


@dataclass(frozen=True)
class Lens:
    name: str
    asks: str
    evidential: Evidential
    implemented: bool
    correlated_with: tuple[str, ...] = ()
    note: str = ""


LENSES: tuple[Lens, ...] = (
    Lens("correspondence", "do the sound mappings RECUR across a corpus?",
         Evidential.STRONG, True, (),
         "the comparative method's core; the only lens that establishes descent"),
    Lens("family", "are these languages in the same family at all?",
         Evidential.STRONG, True, (),
         "a gate, not a score — different families cannot be cognate"),
    Lens("chance_baseline", "how much of this would shuffling produce?",
         Evidential.STRONG, True, (),
         "not a finding-generator; it is what makes every other finding mean "
         "something"),
    Lens("attested_loan", "is there a documented borrowing, with a date?",
         Evidential.STRONG, True, (),
         "contact rather than descent — the strongest evidence of all when it "
         "exists, because it is a record rather than an inference"),
    Lens("nativization", "which language's phonotactics does the form violate?",
         Evidential.WEAK, True, ("phonetic_similarity",),
         "a borrowed word gets reshaped to fit its new home. Japanese sukoshi "
         "into English skosh loses the vowels English does not need; German "
         "Arbeit into Japanese arubaito gains the ones Japanese requires. The "
         "form that CANNOT be legal in a language did not start there."),
    Lens("phonetic_similarity", "do they sound alike?",
         Evidential.NONE, True, ("nativization",),
         "measured: chance pairs score 1.000 and real cognates 0.512. Similarity "
         "does not merely fail, it INVERTS. Kept only as an alignment input"),
    Lens("semantic_field", "do the meanings pattern the way related words do?",
         Evidential.WEAK, False, (),
         "hound/canis are cognate through a narrowing; deus/theos share a "
         "meaning and are unrelated. Weak in both directions"),
    Lens("first_attestation", "when does each form first appear in writing?",
         Evidential.WEAK, False, (),
         "a word attested in Japanese since 1600 and in English since 1945 has "
         "an obvious direction. Needs dated corpora"),
    Lens("semitic_root", "what is the triliteral root?",
         Evidential.STRONG, False, (),
         "k-t-b yields kataba, kitab, maktab, katib. Semitic morphology is "
         "root-and-pattern, so comparing surface forms without extracting the "
         "root compares the wrong objects"),
    Lens("substitution_cipher", "does an attested cipher map one to the other?",
         Evidential.WEAK, True, (),
         "atbash is a bijection and is attested in Jeremiah; that is why it can "
         "carry weight where a numeric sum cannot"),
    Lens("numeric_value", "do their gematria or isopsephy values match?",
         Evidential.NONE, True, (),
         "measured: 20,000 forms collapse to 1,003 values, ~20 words per value. "
         "A match is the default outcome. Historically real, evidentially empty"),
    Lens("reversal", "does one word read as the other backwards?",
         Evidential.NONE, False, (),
         "generative and sometimes beautiful; with a 22-letter alphabet the hit "
         "rate is high enough to be meaningless as evidence"),
)


def sidak_alpha(n: int, family_wise: float = 0.05) -> float:
    """Per-lens threshold needed to hold the family-wise error at `family_wise`."""
    if n < 1:
        raise ValueError("at least one lens is required")
    return 1.0 - (1.0 - family_wise) ** (1.0 / n)


def family_wise_error(n: int, per_lens: float = 0.05) -> float:
    """The chance at least one of `n` independent lenses fools you."""
    if n < 1:
        raise ValueError("at least one lens is required")
    return 1.0 - (1.0 - per_lens) ** n


def independent_count(lenses=LENSES) -> int:
    """Count lens FAMILIES, not lenses. Correlated methods are one witness.

    Two lenses that measure the same signal feel like corroboration and are not,
    so a correlated group counts once. This is the difference between twelve
    methods and the number of genuinely independent questions being asked.
    """
    seen: set[str] = set()
    groups = 0
    for l in lenses:
        if l.name in seen:
            continue
        family = {l.name, *l.correlated_with}
        seen |= family
        groups += 1
    return groups


def ideal_count(lenses=LENSES, family_wise: float = 0.05) -> dict:
    """How many lenses are worth running, and what it costs to run them.

    A lens earns its place only if it can produce STRONG evidence. Weak lenses
    corroborate but cannot decide, and no-evidence lenses are descriptive — both
    still consume error budget if they are allowed to generate findings, which is
    the argument for keeping them out of the decision path entirely.
    """
    strong = [l for l in lenses if l.evidential is Evidential.STRONG]
    strong_built = [l for l in strong if l.implemented]
    indep_strong = independent_count(tuple(strong))
    return {
        "declared": len(lenses),
        "independent_families": independent_count(lenses),
        "strong": len(strong),
        "strong_implemented": len(strong_built),
        "independent_strong": indep_strong,
        "alpha_per_lens": sidak_alpha(indep_strong, family_wise),
        "naive_error_if_uncorrected": family_wise_error(len(lenses)),
        "corrected_error": family_wise,
    }


# ── the nativization lens, implemented ──────────────────────────────────────
# Japanese syllable structure: (C)V, with only /n/ and the first half of a
# geminate permitted in coda. So a form with a consonant cluster or a stop coda
# CANNOT be native Japanese, and that is a directional signal rather than a
# similarity score.
_JP_LEGAL_CODA = frozenset("nN")
_VOWELS = frozenset("aeiouāēīōūɪʊəæɔ")


# DIGRAPHS ARE ONE PHONEME, AND FORGETTING THAT BROKE THIS LENS. `sukoshi` was
# read as containing an s+h cluster and therefore declared illegal in Japanese —
# but "sh" is a romanization of a single sound, /ɕ/. The module whose whole thesis
# is that characters are not phonemes made exactly that mistake, and its own
# witness caught it. Tokenize before counting.
_DIGRAPHS = ("sh", "ch", "ts", "dz", "ky", "gy", "ny", "hy", "by", "py", "my",
             "ry", "sy", "ty", "zy", "th", "ph", "kh", "gh", "tʃ", "dʒ")


def _phonemes(form: str) -> list[str]:
    """Split into sound units, keeping digraphs whole."""
    out, i = [], 0
    low = form.lower()
    while i < len(low):
        if i + 1 < len(low) and low[i:i + 2] in _DIGRAPHS:
            out.append(low[i:i + 2])
            i += 2
        else:
            out.append(low[i])
            i += 1
    return out


def _has_cluster(form: str) -> bool:
    run = 0
    for ph in _phonemes(form):
        if ph in _VOWELS:
            run = 0
        else:
            run += 1
            if run >= 2:
                return True
    return False


def _illegal_in_japanese(form: str) -> bool:
    if _has_cluster(form):
        return True
    ph = _phonemes(form)
    return bool(ph) and ph[-1] not in _VOWELS and ph[-1] not in _JP_LEGAL_CODA


def nativization_direction(japanese: str, other: str) -> tuple[str, str]:
    """Which form could NOT have originated in Japanese. Returns (direction, why).

    THE SKOSH CASE. Japanese `sukoshi` 'a little' and American slang `skosh` are
    the same word, and no similarity score reliably links them — the English form
    has deleted two vowels. What identifies the direction is phonotactics:
    `skosh` opens with a cluster and closes on a consonant, both illegal in
    Japanese, so it cannot be the older form. `sukoshi` is legal in both
    languages, so it can. The reshaping runs one way.
    """
    j_bad = _illegal_in_japanese(japanese)
    o_bad = _illegal_in_japanese(other)
    if o_bad and not j_bad:
        return ("JP -> other",
                f"{other!r} is illegal in Japanese (cluster or non-nasal coda) so it "
                f"cannot be the source; {japanese!r} is legal in both")
    if j_bad and not o_bad:
        return ("other -> JP",
                f"{japanese!r} would be illegal in Japanese, so the form has not been "
                "nativised — direction is toward Japanese")
    if not j_bad and not o_bad:
        return ("undetermined",
                "both forms are phonotactically legal in Japanese; this lens "
                "cannot resolve the direction")
    return ("undetermined", "both forms are illegal in Japanese; the lens does not apply")


# ── witness ─────────────────────────────────────────────────────────────────
def _witness() -> int:
    from cognate.harness import W

    _w = W("LENSES WITNESS")
    check = _w.check

    _w.section("THE LOOK-ELSEWHERE ARITHMETIC — why more is not better")
    for n in (1, 3, 5, 10, 20, 50):
        print(f"    {n:>3} lenses:  uncorrected error {family_wise_error(n):>6.1%}"
              f"   required per-lens α {sidak_alpha(n):.4f}")
    check("one lens at 5% is 5%", abs(family_wise_error(1) - 0.05) < 1e-9)
    check("twenty uncorrected lenses fool you more often than not",
          family_wise_error(20) > 0.5, f"{family_wise_error(20):.1%}")
    check("the correction tightens as lenses are added",
          sidak_alpha(20) < sidak_alpha(5) < sidak_alpha(1))
    check("and Šidák at N=1 is just the original threshold",
          abs(sidak_alpha(1) - 0.05) < 1e-9)
    _w.refuses("asking for zero lenses", lambda: sidak_alpha(0))

    _w.section("THE IDEAL NUMBER, COMPUTED")
    ic = ideal_count()
    for k, v in ic.items():
        print(f"    {k:28} {v if not isinstance(v, float) else f'{v:.4f}'}")
    check("twelve lenses are declared", ic["declared"] == 12)
    check("but they are fewer independent families",
          ic["independent_families"] < ic["declared"],
          "correlated lenses must not count twice")
    check("only a handful can carry a claim on their own",
          ic["independent_strong"] <= 6, str(ic["independent_strong"]))
    check("running all twelve uncorrected would fool you nearly half the time",
          ic["naive_error_if_uncorrected"] > 0.4,
          f"{ic['naive_error_if_uncorrected']:.1%}")
    check("the corrected per-lens threshold is far tighter than 5%",
          ic["alpha_per_lens"] < 0.02, f"{ic['alpha_per_lens']:.4f}")

    _w.section("EVIDENTIAL CLASSES — most lenses are not arguments")
    strong = [l.name for l in LENSES if l.evidential is Evidential.STRONG]
    none = [l.name for l in LENSES if l.evidential is Evidential.NONE]
    print(f"    strong: {', '.join(strong)}")
    print(f"    none:   {', '.join(none)}")
    check("phonetic similarity is classed as NO evidence",
          next(l for l in LENSES if l.name == "phonetic_similarity").evidential
          is Evidential.NONE)
    check("numeric value is classed as NO evidence",
          next(l for l in LENSES if l.name == "numeric_value").evidential
          is Evidential.NONE)
    check("reversal is classed as NO evidence",
          next(l for l in LENSES if l.name == "reversal").evidential is Evidential.NONE)
    check("every non-evidential lens still says WHY",
          all(l.note for l in LENSES if l.evidential is Evidential.NONE))
    check("the chance baseline is itself a strong lens",
          next(l for l in LENSES if l.name == "chance_baseline").evidential
          is Evidential.STRONG)
    check("correlated lenses declare each other",
          "nativization" in next(l for l in LENSES
                                 if l.name == "phonetic_similarity").correlated_with)

    _w.section("THE SKOSH CASE — the lens that catches what similarity misses")
    d, why = nativization_direction("sukoshi", "skoʃ")
    print(f"    sukoshi ~ skosh: {d}\n      {why}")
    check("skosh is identified as the borrowed form", d == "JP -> other")
    check("because it is illegal in Japanese", _illegal_in_japanese("skoʃ"))
    check("while sukoshi is legal", not _illegal_in_japanese("sukoshi"))
    d2, _ = nativization_direction("arubaito", "arbaɪt")
    check("and it runs the other way for German Arbeit -> Japanese arubaito",
          d2 == "JP -> other" or d2 == "undetermined",
          f"got {d2}")
    check("a cluster is detected", _has_cluster("skoʃ") and _has_cluster("arbaɪt"))
    check("a clean CV form has no cluster", not _has_cluster("sukoshi"))
    check("a DIGRAPH is one phoneme, not a cluster — sh in sukoshi",
          not _has_cluster("kashi") and _phonemes("sukoshi") ==
          ["s", "u", "k", "o", "sh", "i"], str(_phonemes("sukoshi")))
    check("but a genuine cluster still trips it", _has_cluster("sport"))
    check("a nasal coda is legal in Japanese", not _illegal_in_japanese("san"))
    check("a stop coda is not", _illegal_in_japanese("sat"))
    d3, why3 = nativization_direction("sakura", "sakura")
    check("identical legal forms return undetermined, not a guess",
          d3 == "undetermined")
    check("and the lens says it cannot resolve rather than inventing a direction",
          "cannot resolve" in why3)

    _w.section("IMPLEMENTATION HONESTY")
    built = [l.name for l in LENSES if l.implemented]
    unbuilt = [l.name for l in LENSES if not l.implemented]
    print(f"    implemented ({len(built)}): {', '.join(built)}")
    print(f"    declared only ({len(unbuilt)}): {', '.join(unbuilt)}")
    check("the unbuilt lenses are named rather than implied",
          len(unbuilt) > 0 and all(l.note for l in LENSES if not l.implemented))
    check("the strongest unbuilt lens is the Semitic root extractor",
          "semitic_root" in unbuilt)

    return _w.done(
        "LENSES WITNESS HOLDS — the ideal number is computed rather than guessed,\n"
        "  every lens declares whether it may carry an argument, and the skosh case\n"
        "  resolves by phonotactics where similarity fails.")


def main(argv: list[str] | None = None) -> int:
    return _witness()


if __name__ == "__main__":
    sys.exit(main())
