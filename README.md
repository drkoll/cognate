# cognate

**Word relatedness by regular sound correspondence, with the chance baseline
built in. Similarity is not evidence.**

Pure Python standard library. No dependencies.

```bash
python3 -m cognate.correspond          # the witness, including the gold standard
python3 -m cognate.correspond pisk fiʃ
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
- **Vowels are excluded from correspondence counts.** Vowel correspondences are
  markedly less regular, which is why the comparative method leans on consonants.
