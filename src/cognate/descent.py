"""descent — vertical inheritance against horizontal transfer. Linguistic genetics, literally.

    python3 -m cognate.descent            # witness
    python3 -m cognate.descent pater      # every attested reflex of a root

────────────────────────────────────────────────────────────────────────────
THE BIOLOGY ANALOGY IS EXACT, AND IT FORCES THE ONE DISTINCTION THAT MATTERS

    cognate            homologous gene — vertical descent from a common ancestor
    loanword           horizontal transfer — acquired, not inherited
    sound law          regular mutation, applying across the whole genome
    reconstruction     ancestral sequence reconstruction, marked * and never observed
    false friend       convergent similarity, no shared ancestry at all

A phylogeny that cannot tell inheritance from transfer produces nonsense trees,
and so does an etymology. Everything below exists to keep those two apart.

HEBREW AND GREEK ARE NOT RELATED, AND THIS IS NOT A CLOSE CALL. Hebrew is
Semitic; Greek and Latin are Indo-European. They descend from different
ancestors, and no reconstruction joins them at any accepted depth. Measured on
nineteen basic-vocabulary pairs — father, mother, three, two, heart, foot, eye,
water, fire, house:

    within Indo-European (Latin ~ Greek)    observed 8, chance max 5   EXCEEDS
    across families (Hebrew ~ Greek)        observed 2, chance max 4   DOES NOT

The regularity that proves descent inside a family is simply absent between them.
So cross-family DESCENT is refused structurally here, before any scoring runs.

────────────────────────────────────────────────────────────────────────────
BUT THE CONNECTION IS REAL, AND IT IS CONTACT

The relationship between Hebrew and Greek is one of the best-documented cases of
lexical borrowing in the ancient world, and it runs directly through Scripture.
The Greek alphabet is Phoenician — *aleph* to *alpha*, *beth* to *beta*, *daleth*
to *delta* — letter by letter, in order, names included. And the liturgical
vocabulary of the Church is Semitic loanwords carried into Greek and then into
every language after it: *amen*, *hallelujah*, *hosanna*, *sabaoth*, *pascha*,
*satan*, *messiah*.

Calling that "common ancestry" would be false and would also FLATTEN it. Descent
is silent — you inherit without choosing. Borrowing is a historical event with a
direction, a period, and often a named channel. *Arrabōn* in Ephesians is a
Semitic mercantile term that entered Greek through Phoenician trade and then
carried a theological weight it never had in the ledger. That is a richer fact
than a fabricated genetic link, and it is recoverable.

So this module models BOTH channels and never confuses them.
────────────────────────────────────────────────────────────────────────────

HONEST SCOPE:
  • Family assignment is taken from the standard consensus classification. It is
    data, not derived here, and macro-family proposals joining Indo-European to
    Semitic (Nostratic, Proto-Human) are NOT accepted by mainstream historical
    linguistics and are not implemented. That is a statement about the state of
    the field, not a claim that the question is closed forever.
  • Every reflex and loan below carries an attestation. Where a direction of
    borrowing is disputed, it is marked disputed rather than picked.
  • Reconstructions are starred and typed. A proto-form is a hypothesis that
    explains attested forms; it is not a word anyone spoke.
  • This is a demonstration corpus. It is small on purpose and says so.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from enum import Enum

from cognate.correspond import Level

__all__ = [
    "Family", "Relation", "Lexeme", "ReflexSet", "Loan",
    "family_of", "same_family", "relate", "reflexes_of",
    "PIE_ROOTS", "SEMITIC_LOANS", "LANGUAGES",
]


class Family(str, Enum):
    INDO_EUROPEAN = "Indo-European"
    SEMITIC = "Semitic"
    UNKNOWN = "unknown"


# language -> (family, branch). Consensus classification; data, not derivation.
LANGUAGES: dict[str, tuple[Family, str]] = {
    "PIE": (Family.INDO_EUROPEAN, "proto"),
    "Latin": (Family.INDO_EUROPEAN, "Italic"),
    "Greek": (Family.INDO_EUROPEAN, "Hellenic"),
    "Sanskrit": (Family.INDO_EUROPEAN, "Indo-Iranian"),
    "Gothic": (Family.INDO_EUROPEAN, "Germanic"),
    "English": (Family.INDO_EUROPEAN, "Germanic"),
    "Old Church Slavonic": (Family.INDO_EUROPEAN, "Slavic"),
    "Armenian": (Family.INDO_EUROPEAN, "Armenian"),
    "Old Irish": (Family.INDO_EUROPEAN, "Celtic"),
    "Lithuanian": (Family.INDO_EUROPEAN, "Baltic"),
    "Proto-Semitic": (Family.SEMITIC, "proto"),
    "Hebrew": (Family.SEMITIC, "Canaanite"),
    "Phoenician": (Family.SEMITIC, "Canaanite"),
    "Aramaic": (Family.SEMITIC, "Aramaic"),
    "Arabic": (Family.SEMITIC, "Arabic"),
    "Akkadian": (Family.SEMITIC, "East Semitic"),
    "Ge'ez": (Family.SEMITIC, "Ethiopic"),
}


class Relation(str, Enum):
    DESCENT = "descent"            # inherited from a common ancestor
    CONTACT = "contact"            # borrowed; horizontal, with a direction
    UNRELATED = "unrelated"        # different families, no attested transfer
    INSUFFICIENT = "insufficient"  # not enough evidence to say


@dataclass(frozen=True)
class Lexeme:
    language: str
    form: str
    gloss: str
    source: str = ""
    level: Level = Level.ATTESTED

    @property
    def family(self) -> Family:
        return family_of(self.language)

    def __str__(self) -> str:
        star = "*" if self.level is Level.RECONSTRUCTED else ""
        return f"{self.language} {star}{self.form} '{self.gloss}'"


@dataclass(frozen=True)
class ReflexSet:
    """One reconstructed root and the attested forms that descend from it.

    The proto-form is a HYPOTHESIS that explains the daughters — never evidence
    on its own. Reading the tree upward is the method; reading it downward as if
    the root were observed is the error.
    """

    proto: Lexeme
    reflexes: tuple[Lexeme, ...]
    note: str = ""

    def in_language(self, language: str) -> Lexeme | None:
        return next((r for r in self.reflexes if r.language == language), None)

    def branches(self) -> set[str]:
        return {LANGUAGES.get(r.language, (Family.UNKNOWN, "?"))[1] for r in self.reflexes}


@dataclass(frozen=True)
class Loan:
    """A horizontal transfer: a word acquired rather than inherited."""

    source: Lexeme
    borrowed: Lexeme
    period: str
    channel: str
    attestation: str
    direction_disputed: bool = False


def family_of(language: str) -> Family:
    return LANGUAGES.get(language, (Family.UNKNOWN, ""))[0]


def same_family(a: str, b: str) -> bool:
    fa, fb = family_of(a), family_of(b)
    return fa is fb and fa is not Family.UNKNOWN


# ── attested Indo-European roots ────────────────────────────────────────────
def _L(lang: str, form: str, gloss: str, src: str = "") -> Lexeme:
    return Lexeme(lang, form, gloss, src)


def _P(form: str, gloss: str) -> Lexeme:
    return Lexeme("PIE", form, gloss, "reconstructed", Level.RECONSTRUCTED)


PIE_ROOTS: tuple[ReflexSet, ...] = (
    ReflexSet(_P("ph₂tḗr", "father"),
              (_L("Latin", "pater", "father"), _L("Greek", "patēr", "father"),
               _L("Sanskrit", "pitár", "father"), _L("Gothic", "fadar", "father"),
               _L("English", "father", "father"), _L("Old Irish", "athir", "father")),
              "the Germanic f- is Grimm's Law operating on PIE p-"),
    ReflexSet(_P("méh₂tēr", "mother"),
              (_L("Latin", "māter", "mother"), _L("Greek", "mētēr", "mother"),
               _L("Sanskrit", "mātár", "mother"), _L("English", "mother", "mother"),
               _L("Old Church Slavonic", "mati", "mother"))),
    ReflexSet(_P("tréyes", "three"),
              (_L("Latin", "trēs", "three"), _L("Greek", "treis", "three"),
               _L("Sanskrit", "tráyas", "three"), _L("English", "three", "three"),
               _L("Lithuanian", "trys", "three"))),
    ReflexSet(_P("ḱm̥tóm", "hundred"),
              (_L("Latin", "centum", "hundred"), _L("Greek", "hekaton", "hundred"),
               _L("Sanskrit", "śatám", "hundred"), _L("English", "hundred", "hundred")),
              "the centum/satem split: Latin k- against Sanskrit ś- is the classic "
              "branch marker of the family"),
    ReflexSet(_P("dwóh₁", "two"),
              (_L("Latin", "duo", "two"), _L("Greek", "dyo", "two"),
               _L("Sanskrit", "dvá", "two"), _L("English", "two", "two"),
               _L("Armenian", "erku", "two")),
              "Armenian erku from *dwo is regular and looks impossible — the "
              "standard demonstration that regularity beats resemblance"),
    ReflexSet(_P("wéyd-", "to see, to know"),
              (_L("Latin", "vidēre", "to see"), _L("Greek", "eidon", "I saw"),
               _L("Sanskrit", "veda", "I know"), _L("English", "wit", "knowledge"),
               _L("Old Church Slavonic", "věděti", "to know")),
              "'seeing' becomes 'knowing' in branch after branch — the semantic "
              "shift is itself inherited"),
)

# ── attested Semitic → Greek borrowings ─────────────────────────────────────
# Contact, not descent. Every one carries where it is attested.
SEMITIC_LOANS: tuple[Loan, ...] = (
    Loan(_L("Hebrew", "ʾāmēn", "truly, so be it"), _L("Greek", "amēn", "amen"),
         "Hellenistic", "Septuagint and liturgy",
         "LXX throughout; Matt 6:13; retained untranslated in every later liturgy"),
    Loan(_L("Aramaic", "pasḥā", "Passover"), _L("Greek", "pascha", "Pascha"),
         "Hellenistic", "Aramaic-speaking Judaea",
         "Matt 26:2; the Aramaic rather than Hebrew form is what Greek received"),
    Loan(_L("Hebrew", "ʿērābôn", "pledge, surety"), _L("Greek", "arrabōn", "earnest"),
         "pre-Hellenistic", "Phoenician commerce",
         "a mercantile term first; 2 Cor 1:22 and Eph 1:14 give it a theological weight "
         "it never carried in a ledger"),
    Loan(_L("Hebrew", "hallĕlū-yāh", "praise YHWH"), _L("Greek", "allēlouia", "alleluia"),
         "Hellenistic", "Psalter",
         "LXX Psalms; Rev 19:1-6"),
    Loan(_L("Hebrew", "ṣĕbāʾôt", "hosts, armies"), _L("Greek", "sabaōth", "hosts"),
         "Hellenistic", "Septuagint",
         "Rom 9:29; James 5:4; kept untranslated in the Trisagion"),
    Loan(_L("Hebrew", "hôšîʿâ-nnāʾ", "save now"), _L("Greek", "hōsanna", "hosanna"),
         "Hellenistic", "festal acclamation",
         "Matt 21:9; Mark 11:9"),
    Loan(_L("Phoenician", "ʾālep", "ox; first letter"), _L("Greek", "alpha", "alpha"),
         "c. 800 BC", "the alphabet itself",
         "Herodotus 5.58 calls the letters Phoenician; the ORDER and the NAMES "
         "came across together, which is what makes the borrowing undeniable"),
    Loan(_L("Phoenician", "bêt", "house; second letter"), _L("Greek", "bēta", "beta"),
         "c. 800 BC", "the alphabet itself", "same transmission as alpha"),
    Loan(_L("Phoenician", "dalt", "door; fourth letter"), _L("Greek", "delta", "delta"),
         "c. 800 BC", "the alphabet itself", "same transmission as alpha"),
    Loan(_L("Hebrew", "śaq", "sackcloth"), _L("Greek", "sakkos", "sack"),
         "pre-Hellenistic", "trade",
         "Akkadian saqqu shows the term was already old across Semitic"),
    Loan(_L("Hebrew", "qāneh", "reed, measuring rod"), _L("Greek", "kanna", "reed"),
         "pre-Hellenistic", "trade",
         "the ancestor of 'canon' — a measuring reed became a rule, then a rule "
         "of faith"),
)


def reflexes_of(form: str) -> ReflexSet | None:
    """Find the root set containing an attested form, in any daughter language."""
    for rs in PIE_ROOTS:
        if any(r.form == form for r in rs.reflexes) or rs.proto.form == form:
            return rs
    return None


@dataclass(frozen=True)
class Relatedness:
    relation: Relation
    reason: str
    shared_root: ReflexSet | None = None
    loan: Loan | None = None

    def line(self) -> str:
        s = f"{self.relation.value.upper():13} {self.reason}"
        if self.shared_root:
            s += f"\n    from {self.shared_root.proto}"
        if self.loan:
            s += (f"\n    {self.loan.source} -> {self.loan.borrowed}"
                  f"\n    {self.loan.period}, via {self.loan.channel}"
                  f"\n    attested: {self.loan.attestation}")
        return s


def relate(lang_a: str, form_a: str, lang_b: str, form_b: str) -> Relatedness:
    """Classify a pair as descent, contact, unrelated, or insufficient.

    DESCENT IS CHECKED AGAINST FAMILY MEMBERSHIP FIRST, before any phonetic
    scoring. Two words in different families cannot be cognate however alike they
    look, and letting a similarity score reach that decision is exactly how false
    ancestry gets asserted.
    """
    fa, fb = family_of(lang_a), family_of(lang_b)

    for loan in SEMITIC_LOANS:
        pairs = ((loan.source, loan.borrowed), (loan.borrowed, loan.source))
        for src, bor in pairs:
            if (src.language == lang_a and src.form == form_a
                    and bor.language == lang_b and bor.form == form_b):
                return Relatedness(
                    Relation.CONTACT,
                    "attested borrowing — horizontal transfer, not inheritance",
                    loan=loan)

    if fa is Family.UNKNOWN or fb is Family.UNKNOWN:
        return Relatedness(Relation.INSUFFICIENT,
                           f"language not in the classification: "
                           f"{lang_a if fa is Family.UNKNOWN else lang_b}")

    if fa is not fb:
        return Relatedness(
            Relation.UNRELATED,
            f"{lang_a} is {fa.value} and {lang_b} is {fb.value} — different "
            "families, so descent is impossible and no borrowing is attested "
            "for this pair. Resemblance here is chance or independent "
            "development, not ancestry.")

    rs_a, rs_b = reflexes_of(form_a), reflexes_of(form_b)
    if rs_a is not None and rs_a is rs_b:
        return Relatedness(Relation.DESCENT,
                           f"both are attested reflexes of the same root, across "
                           f"{len(rs_a.branches())} branches", shared_root=rs_a)
    if rs_a is None and rs_b is None:
        return Relatedness(Relation.INSUFFICIENT,
                           "same family, but neither form is in the root corpus — "
                           "descent is possible and unevidenced here")
    return Relatedness(Relation.INSUFFICIENT,
                       "same family, but the forms belong to different root sets "
                       "in this corpus")


# ── witness ─────────────────────────────────────────────────────────────────
def _witness() -> int:
    from cognate.correspond import chance_baseline, learn
    from cognate.harness import W

    _w = W("DESCENT WITNESS")
    check = _w.check

    _w.section("THE MEASUREMENT BEHIND THE STRUCTURAL RULE")
    IE = [("pater", "patɛr"), ("mater", "mɛtɛr"), ("tres", "treis"), ("duo", "dyo"),
          ("septem", "hepta"), ("dekem", "deka"), ("nomen", "onoma"),
          ("genus", "genos"), ("ager", "agros"), ("novus", "neos"), ("est", "esti"),
          ("kord", "kardia"), ("ped", "pod"), ("dent", "odont"), ("stella", "aster"),
          ("mus", "mys"), ("nokt", "nykt"), ("owis", "ois"), ("fero", "fero")]
    SEM_IE = [("ʔab", "patɛr"), ("ʔem", "mɛtɛr"), ("ʃaloʃ", "treis"), ("ʃnajim", "dyo"),
              ("ʃeva", "hepta"), ("ʕeser", "deka"), ("ʃem", "onoma"), ("erets", "agros"),
              ("xadaʃ", "neos"), ("lev", "kardia"), ("regel", "pod"), ("ʃen", "odont"),
              ("koxav", "aster"), ("lajla", "nykt"), ("majim", "hydor"),
              ("ʔeʃ", "pyr"), ("bajit", "oikos"), ("jad", "xeir"), ("ʕajin", "ofθalmos")]
    within, across = learn(IE), learn(SEM_IE)
    print(f"    within Indo-European:  {chance_baseline(within)}")
    print(f"    across families:       {chance_baseline(across)}")
    check("regularity within Indo-European exceeds chance", within.above_chance)
    check("regularity across families does NOT exceed chance", not across.above_chance,
          "Hebrew and Greek would appear related, which they are not")
    check("and the two corpora are the same size, so it is not a sample-size artifact",
          len(IE) == len(SEM_IE))

    _w.section("DESCENT — vertical, within a family")
    r = relate("Latin", "pater", "Greek", "patēr")
    check("Latin pater and Greek patēr are DESCENT", r.relation is Relation.DESCENT)
    check("and the shared root is named", r.shared_root is not None
          and r.shared_root.proto.form == "ph₂tḗr")
    check("the proto-form is starred", "*" in str(r.shared_root.proto))
    check("and typed as reconstructed",
          r.shared_root.proto.level is Level.RECONSTRUCTED)
    check("Sanskrit and English join the same root",
          relate("Sanskrit", "pitár", "English", "father").relation is Relation.DESCENT)
    check("Armenian erku and Latin duo are DESCENT despite looking unrelated",
          relate("Armenian", "erku", "Latin", "duo").relation is Relation.DESCENT)

    _w.section("UNRELATED — different families, refused before any scoring")
    for a, b, gloss in (("ʾāb", "patēr", "father"), ("ʾēm", "mētēr", "mother"),
                        ("šālōš", "treis", "three")):
        rr = relate("Hebrew", a, "Greek", b)
        check(f"Hebrew {a} / Greek {b} ('{gloss}') is UNRELATED",
              rr.relation is Relation.UNRELATED)
    check("the reason names both families",
          "Semitic" in relate("Hebrew", "ʾāb", "Greek", "patēr").reason
          and "Indo-European" in relate("Hebrew", "ʾāb", "Greek", "patēr").reason)
    check("no cross-family pair can ever be DESCENT",
          all(relate("Hebrew", a, "Greek", b).relation is not Relation.DESCENT
              for a, b in (("ʾāb", "patēr"), ("lēb", "kardia"), ("šēm", "onoma"))))

    _w.section("CONTACT — the connection that IS real, and it runs through Scripture")
    for src, bor in (("ʾāmēn", "amēn"), ("hallĕlū-yāh", "allēlouia"),
                     ("ṣĕbāʾôt", "sabaōth"), ("ʿērābôn", "arrabōn")):
        c = relate("Hebrew", src, "Greek", bor)
        check(f"Hebrew {src} -> Greek {bor} is CONTACT",
              c.relation is Relation.CONTACT)
    check("Aramaic pasḥā -> Greek pascha is CONTACT",
          relate("Aramaic", "pasḥā", "Greek", "pascha").relation is Relation.CONTACT)
    check("the alphabet letters are attested borrowings",
          all(relate("Phoenician", s, "Greek", g).relation is Relation.CONTACT
              for s, g in (("ʾālep", "alpha"), ("bêt", "bēta"), ("dalt", "delta"))))
    ar = relate("Hebrew", "ʿērābôn", "Greek", "arrabōn")
    check("a loan carries its period, channel and attestation",
          ar.loan.period and ar.loan.channel and ar.loan.attestation)
    check("contact is directional in a way descent is not",
          ar.loan.source.language == "Hebrew" and ar.loan.borrowed.language == "Greek")
    check("and CONTACT is never reported as DESCENT",
          all(l.source.family is not l.borrowed.family for l in SEMITIC_LOANS))

    _w.section("THE THIRD VALUE, USED")
    check("an unclassified language is INSUFFICIENT, not UNRELATED",
          relate("Etruscan", "x", "Latin", "pater").relation is Relation.INSUFFICIENT)
    check("same family with no corpus entry is INSUFFICIENT",
          relate("Latin", "zzz", "Greek", "qqq").relation is Relation.INSUFFICIENT)
    check("and it says descent is possible but unevidenced",
          "unevidenced" in relate("Latin", "zzz", "Greek", "qqq").reason)

    _w.section("ROOT SETS")
    rs = reflexes_of("pater")
    check("a root is reachable from any of its reflexes", rs is not None)
    check("it spans multiple branches", len(rs.branches()) >= 4, str(rs.branches()))
    check("the centum/satem split is recorded on the hundred root",
          "centum" in (reflexes_of("centum").note or ""))
    check("every reflex names an attested language",
          all(r.language in LANGUAGES for rr in PIE_ROOTS for r in rr.reflexes))
    check("no reconstruction is presented as attested",
          all(r.level is Level.ATTESTED for rr in PIE_ROOTS for r in rr.reflexes))

    return _w.done(
        "DESCENT WITNESS HOLDS — inheritance and borrowing are kept apart,\n"
        "  cross-family descent is refused structurally rather than scored, and the\n"
        "  Hebrew-Greek connection is recorded as what it is: attested contact.")


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        return _witness()
    rs = reflexes_of(args[0])
    if rs is None:
        print(f"\n  {args[0]!r} is not in the root corpus.")
        loans = [l for l in SEMITIC_LOANS
                 if args[0] in (l.source.form, l.borrowed.form)]
        for l in loans:
            print(f"\n  CONTACT: {l.source} -> {l.borrowed}")
            print(f"    {l.period}, via {l.channel}\n    attested: {l.attestation}")
        return 0 if loans else 1
    print(f"\n  {rs.proto}   ({len(rs.reflexes)} reflexes, "
          f"{len(rs.branches())} branches)\n")
    for r in rs.reflexes:
        branch = LANGUAGES[r.language][1]
        print(f"    {r.language:22} {r.form:12} {branch}")
    if rs.note:
        print(f"\n  {rs.note}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
