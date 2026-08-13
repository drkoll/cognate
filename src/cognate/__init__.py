"""cognate — word relatedness by regular correspondence, with the chance baseline built in.

    from cognate import learn, judge, GRIMM_CORPUS

    corr = learn(GRIMM_CORPUS)
    print(judge("pisk", "fiʃ", corr).line())     # SUPPORTED 0.600
    print(judge("θeos", "deus", corr).line())    # REFUTED   0.000

THE ONE IDEA: similarity is not evidence, recurrence is. Scored by how alike they
sound, `mata`/`mati` (Malay and Greek 'eye', pure chance) rates 1.000 while
`piscis`/`fish` (a textbook cognate) rates 0.512. Scored by whether their sound
correspondences RECUR across a corpus, those numbers become 0.100 and 1.000.

Every verdict is three-valued — SUPPORTED, REFUTED, or INSUFFICIENT — and a thin
corpus produces INSUFFICIENT rather than a confident guess.

`descent` adds the distinction that makes this linguistic GENETICS rather than
word-matching: vertical inheritance against horizontal transfer.

    relate("Latin", "pater", "Greek", "patēr")     DESCENT   — PIE *ph₂tḗr
    relate("Hebrew", "ʾāb", "Greek", "patēr")      UNRELATED — different families
    relate("Hebrew", "ʾāmēn", "Greek", "amēn")     CONTACT   — attested borrowing

Hebrew is Semitic and Greek is Indo-European, so cognacy between them is refused
structurally, before any scoring. The connection between them is real and it is
BORROWING — amen, alleluia, sabaoth, hosanna, pascha, and the alphabet itself.

`cipher` handles the substitution systems, and separates the two kinds sharply:
atbash is a BIJECTION, so `atbash("ששך") == "בבל"` — Sheshach is Babel, and
Jeremiah says so twice. Gematria is a SUM, so it is many-to-one: 20,000 forms
collapse to ~1,000 values, roughly twenty words per value. The first can carry an
argument. The second cannot, and `crowding()` measures exactly why not.

`lenses` answers how many methods to run at once. The answer is not "as many as
possible": twenty independent tests at the usual 5% threshold fool you 64% of the
time. Šidák gives the correction, `ideal_count` computes the optimum, and every
lens declares whether it is allowed to carry an argument alone.
"""

from __future__ import annotations

from cognate.correspond import (
    EXCLUDED,
    GRIMM_CORPUS,
    Correspondences,
    Form,
    Judgement,
    Level,
    Verdict,
    align,
    chance_baseline,
    judge,
    learn,
    score_pair,
)
from cognate.cipher import (
    GREEK_ALPHABET,
    HEBREW_ALPHABET,
    SYSTEMS,
    System,
    albam,
    atbash,
    collisions,
    crowding,
    decode,
    encode,
    value,
)
from cognate.descent import (
    LANGUAGES,
    PIE_ROOTS,
    SEMITIC_LOANS,
    Family,
    Lexeme,
    Loan,
    ReflexSet,
    Relation,
    family_of,
    reflexes_of,
    relate,
    same_family,
)
from cognate.lenses import (
    LENSES,
    Evidential,
    Lens,
    family_wise_error,
    ideal_count,
    independent_count,
    nativization_direction,
    sidak_alpha,
)
from cognate.phones import FEATURES, distance, is_vowel, known

__version__ = "0.1.0"
__all__ = [
    "learn", "judge", "score_pair", "align", "chance_baseline",
    "Correspondences", "Judgement", "Form", "Level", "Verdict",
    "GRIMM_CORPUS", "EXCLUDED",
    "FEATURES", "distance", "is_vowel", "known",
    # descent vs contact — linguistic genetics
    "relate", "reflexes_of", "family_of", "same_family",
    "Relation", "Family", "Lexeme", "ReflexSet", "Loan",
    "PIE_ROOTS", "SEMITIC_LOANS", "LANGUAGES",
    # ciphers — bijections may argue, sums may not
    "value", "encode", "decode", "atbash", "albam", "collisions", "crowding",
    "System", "SYSTEMS", "HEBREW_ALPHABET", "GREEK_ALPHABET",
    # how many lenses to run, and which may carry a claim
    "Lens", "LENSES", "Evidential", "sidak_alpha", "family_wise_error",
    "independent_count", "ideal_count", "nativization_direction",
    "__version__",
]
