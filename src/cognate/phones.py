"""phones — sounds as bundles of articulatory features, not as letters.

Distance between two sounds is the distance between how they are MADE: where in
the mouth, by what manner, voiced or not. That is the only principled basis for
alignment, and it is why `p` is near `f` (same lips, different manner) while `p`
is far from `i` (a stop is not a vowel at all).

STRING EDIT DISTANCE IS THE WRONG TOOL and it is what most word-similarity code
reaches for. Levenshtein says `bad` and `bat` differ by one, and says the same of
`bad` and `bao` — but /d/→/t/ is a voicing change that whole languages undergo
systematically, while /d/→/o/ is not a sound change at all. Features encode that;
characters cannot.

HONEST SCOPE: this is a working subset of IPA sufficient for Indo-European
consonant comparison, not a complete phonology. Tone, length, nasalisation,
secondary articulation and click series are absent. Vowels are deliberately
coarse — vowel correspondences are famously less regular than consonants, and the
comparative method leans on consonants for exactly that reason.
"""

from __future__ import annotations

__all__ = ["FEATURES", "distance", "is_vowel", "known"]

# (place 1=labial .. 9=vowel, manner, voiced)
FEATURES: dict[str, tuple[int, str, int]] = {
    "p": (1, "stop", 0), "b": (1, "stop", 1), "f": (1, "fric", 0), "v": (1, "fric", 1),
    "m": (1, "nasal", 1), "w": (1, "glide", 1),
    "θ": (2, "fric", 0), "ð": (2, "fric", 1),
    "t": (3, "stop", 0), "d": (3, "stop", 1), "s": (3, "fric", 0), "z": (3, "fric", 1),
    "n": (3, "nasal", 1), "l": (3, "lateral", 1), "r": (3, "rhotic", 1),
    "ʃ": (4, "fric", 0), "ʒ": (4, "fric", 1), "j": (4, "glide", 1),
    "k": (5, "stop", 0), "g": (5, "stop", 1), "x": (5, "fric", 0), "ŋ": (5, "nasal", 1),
    "h": (6, "fric", 0),
    "a": (9, "vowel", 1), "e": (9, "vowel", 1), "i": (9, "vowel", 1),
    "o": (9, "vowel", 1), "u": (9, "vowel", 1), "ə": (9, "vowel", 1),
}

_PLACE_W, _MANNER_W, _VOICE_W = 0.12, 0.35, 0.15


def known(sound: str) -> bool:
    return sound in FEATURES


def is_vowel(sound: str) -> bool:
    return FEATURES.get(sound, (0, "", 0))[1] == "vowel"


def distance(a: str, b: str) -> float:
    """Featural distance in 0..1. Identical is 0; unrelated is 1.

    A vowel and a consonant are maximally distant rather than merely different —
    they are not candidates for the same correspondence, and letting them align
    cheaply is how spurious matches enter.
    """
    if a == b:
        return 0.0
    if a not in FEATURES or b not in FEATURES:
        return 1.0
    pa, ma, va = FEATURES[a]
    pb, mb, vb = FEATURES[b]
    if (ma == "vowel") != (mb == "vowel"):
        return 1.0
    return min(1.0, _PLACE_W * abs(pa - pb)
               + (_MANNER_W if ma != mb else 0.0)
               + (_VOICE_W if va != vb else 0.0))
