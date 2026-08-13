# cognate

**Word relatedness by regular sound correspondence, with the chance baseline
built in. Similarity is not evidence.**

Pure Python standard library. No dependencies.

```bash
python3 -m cognate.correspond          # the witness, including the gold standard
python3 -m cognate.correspond pisk fiʃ
python3 -m cognate.descent             # descent against contact
python3 -m cognate.cipher              # substitution systems and the collision floor
python3 -m cognate.lenses              # how many methods to run at once
```

## The numbers that justify the whole design

Scored by phonetic similarity — how alike two words *sound*:

| pair | | similarity |
|---|---|---|
| `mata` / `mati` | Malay and Greek 'eye', **pure chance** | **1.000** |
| `bad` / `bad` | Persian and English, **pure chance** | **1.000** |
| `theos` / `deus` | both 'god', **famously not cognate** | 0.845 |
| `piscis` / `fish` | **textbook Grimm cognate** | 0.512 |

The chance pairs score perfectly and a real cognate scores worst. **Any tool that
ranks word pairs by resemblance will confidently produce nonsense** — and that is
most of what circulates as etymology.

Scored by whether their correspondences **recur** across a corpus, the same pairs:

| | similarity | correspondence |
|---|---|---|
| `piscis` / `fish` | 0.512 | **0.600** ✓ supported |
| `cord` / `heart` | — | **0.933** ✓ supported |
| `theos` / `deus` | 0.845 | **0.000** ✗ refuted |
| `mata` / `mati` | 1.000 | **0.100** ✗ refuted |

Real cognates 0.600–0.933, false friends 0.000–0.100. A clean gap where
similarity had them inverted.

## It re-derives Grimm's Law rather than being told it

Given nineteen Latin/Greek–English pairs and no rules:

```
p <-> f   7x      d <-> t   6x      k <-> h   5x
t <-> θ   3x      g <-> k   3x
```

## The chance baseline is not optional

Any alignment of any two word lists produces *some* recurring pairs. The question
is how many to expect for nothing:

```
observed max 7, chance mean 2.9, chance max 5 over shuffled pairings
```

Shuffle the pairings, re-derive, repeat 300 times. Whatever survives is what the
corpus gives you for free. Without that comparison a recurrence count is a number
with no scale — and the threshold for "regular" is set *above* measured chance
rather than at an arbitrary constant.

## Three levels, which is what literal and theoretical mean here

| | |
|---|---|
| **ATTESTED** | a form somebody recorded, with a source |
| **CORRESPONDENCE** | a mapping derived from attested forms, with a count |
| **RECONSTRUCTED** | a proto-form nobody ever heard — always written `*` |

Confusing the third for the first is the characteristic failure of amateur
etymology, so the levels are typed and a reconstruction cannot be printed as a
citation.

## Linguistic genetics: descent against contact

The biology analogy is exact, and it forces the distinction the whole thing turns
on:

| linguistics | biology |
|---|---|
| cognate | homologous gene — vertical descent |
| loanword | horizontal transfer — acquired, not inherited |
| sound law | regular mutation across the genome |
| reconstruction | ancestral sequence reconstruction, never observed |
| false friend | convergent similarity, no shared ancestry |

**Hebrew and Greek are not related.** Hebrew is Semitic; Greek and Latin are
Indo-European. Measured on nineteen basic-vocabulary pairs of each kind:

```
within Indo-European (Latin ~ Greek)   observed 8, chance max 5   EXCEEDS
across families (Hebrew ~ Greek)       observed 2, chance max 4   DOES NOT
```

Same corpus size, opposite result. So cross-family descent is refused
*structurally*, before any phonetic score runs.

**But the connection is real, and it is contact.** The Greek alphabet is
Phoenician letter by letter, names and order included — *aleph→alpha*,
*beth→beta*, *daleth→delta*. And the liturgical vocabulary of the Church is
Semitic loanwords carried into Greek: *amen*, *alleluia*, *sabaoth*, *hosanna*,
*pascha*, *arrabōn*.

Calling that common ancestry would be false and would also *flatten* it. Descent
is silent — you inherit without choosing. Borrowing is a historical event with a
direction, a period, and a channel:

```
CONTACT   Hebrew ʿērābôn 'pledge, surety' -> Greek arrabōn 'earnest'
          pre-Hellenistic, via Phoenician commerce
          a mercantile term first; 2 Cor 1:22 and Eph 1:14 give it a
          theological weight it never carried in a ledger
```

## Ciphers: a bijection may argue, a sum may not

Both are historically real. Only one is evidence, and the difference is
arithmetic rather than taste.

**Atbash is a bijection** — first letter for last, ב for ש. One input, one
output, no collisions:

```
atbash(ששך) = בבל        Sheshach = Babel
```

Jeremiah writes both the cipher and the plain word in the same book (25:26 and
51:41), so the key is attested rather than assumed. A bijective map that lands
on an attested word is a real constraint.

**Gematria is a sum**, and sums are many-to-one. Measured, not asserted — 18,222
Hebrew forms:

| | |
|---|---|
| distinct values produced | 988 |
| words per value | **18.4** |
| values with at least one collision | **86.4%** |
| most crowded value (160) | **86 different words** |

A gematria "match" is the *default outcome*, not a finding. `crowding()` returns
these numbers for any alphabet so the floor is visible before anyone builds on
it. The system is real; its evidential weight is near zero, and the package says
so in the same breath it implements it.

## How many lenses? The number is computed, not chosen

Every method you add is another chance to find a pattern that is not there. One
test at the usual 5% threshold risks 5%. Twenty independent tests risk

```
1 - (0.95)^20  =  64%
```

More likely than not to produce something spurious. This is the look-elsewhere
effect, and it is how a wide-ranging comparative project drifts into numerology
without anyone being dishonest.

The Šidák correction says what each lens must clear to hold the family-wise
error at 5%:

| lenses | uncorrected error | required per-lens α |
|---|---|---|
| 1 | 5.0% | 0.0500 |
| 5 | 22.6% | 0.0102 |
| 12 | **46.0%** | 0.0043 |
| 20 | **64.2%** | 0.0026 |

**Adding a lens raises the standard for every finding you already had.** That is
the honest sense in which there is an ideal number.

The twelve lenses declared here are not twelve *witnesses*. Correlated ones
collapse into families, and only some may carry a claim at all, which leaves
**5 independent strong lenses** — so the operative threshold is α = 0.0102, the
N=5 row, not the N=12 row. Single digits, not dozens.

Correlated lenses are worse than useless: two methods measuring the same signal
feel like corroboration and are not, so each lens declares what it correlates
with and the count discounts the family. Three lenses are classed as carrying
**no evidential weight at all** — phonetic similarity, numeric value, reversal —
and are kept because they are useful *inputs*, never arguments.

## The skosh case — what similarity would have missed

Japanese *sukoshi* 'a little' and American GI slang *skosh* are the same word.
Phonetic similarity is not what shows it. **Phonotactics** is:

```
sukoshi ~ skosh:  JP -> other
  'skoʃ' is illegal in Japanese (cluster or non-nasal coda) so it cannot be
  the source; 'sukoshi' is legal in both
```

Japanese syllables are (C)V and only /n/ may close one. `skoʃ` violates both
rules, so it cannot have started there — the direction falls out of the grammar
rather than a judgement call. Run the other way, German *Arbeit* → Japanese
*arubaito* gains exactly the vowels Japanese requires.

The lens returns `undetermined` when both forms are legal, rather than guessing.

> This lens was also where the package caught itself. The first version read
> `sukoshi` as containing an s+h *cluster* and declared it illegal in Japanese —
> but "sh" is one phoneme, /ɕ/, spelled with two letters. The module whose entire
> thesis is that characters are not sounds had made exactly that mistake, and its
> own witness failed on it. Digraphs are now tokenized before anything counts
> them.

## Honest scope — some limits are permanent

- **The method cannot distinguish inheritance from early borrowing.** A word
  borrowed before a sound shift undergoes that shift and looks perfectly
  inherited. This is a limit of comparative linguistics itself; no computation
  removes it, and every SUPPORTED verdict says so.
- **Semantics is not scored.** `hound`/`canis` are cognate though the meaning
  narrowed; `deus`/`theos` share a meaning and are not. Meaning is weak evidence
  in both directions, so it is flagged and never scored.
- **Nursery and echoic words are excluded, not scored.** `mama`, `papa`, `cuckoo`
  recur worldwide from infant phonology and imitation. Including them inflates
  everything.
- **The corpus here is a demonstration**, nineteen pairs. Real work needs Swadesh
  lists across many languages — and every verdict reports its own sample size, so
  a thin corpus returns INSUFFICIENT instead of a confident guess.
- **Macro-family proposals are not implemented.** Nostratic and similar attempts
  to join Indo-European to Semitic are not accepted by mainstream historical
  linguistics. That is a statement about the state of the field, not a claim the
  question is closed forever.
- **Vowels are excluded from correspondence counts.** Vowel correspondences are
  markedly less regular, which is why the comparative method leans on consonants.
- **Šidák assumes the lenses are independent.** They are not entirely, which is
  why each one declares its correlations rather than having the assumption waved
  away. The true correction sits between Šidák and Bonferroni; both approximate,
  both far better than the usual practice of no correction at all.
- **Four of the twelve lenses are declared but not built** — semantic field,
  first attestation, Semitic triliteral root, reversal. They are named so the set
  is honest about its own coverage; the strongest of them is the root extractor,
  since comparing Semitic surface forms without extracting k-t-b compares the
  wrong objects.
