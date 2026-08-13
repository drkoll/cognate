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
    "__version__",
]
