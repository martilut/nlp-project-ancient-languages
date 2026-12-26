# Reading Garber's note anchors

One decision per linked note. Work from the private `second-reader.csv`, `notes.jsonl`, `meyer-train.jsonl` and `meyer-dev.jsonl`. Never inspect a test file or model output. Use the numeric suffix of each note ID, including suffix 245 of the named reference. Check the original clause, corresponding English and note, then choose one principal function. Preserve alternatives and unresolved issues separately. Work independently until both sheets have been frozen.

All positions count zero-based whitespace tokens in A1 fields and stop **before** the stated end. `en_token` is the token with the last letter or digit before the footnote, or −1 for a note before the text. `en_start` and `en_stop` enclose a punctuation-delimited window. Punctuation can split a clause or contain several instructions. Read the surrounding passage whenever necessary. Correct source spans in `de_start,de_stop` must select the affected occurrence, including a possessive if needed. Keep the preset English anchors unchanged.

## Decision guide

Ask first whether the translator adopted a different source reading.

1. `import` when the note explicitly says another witness supplies the chosen translation at this location. A general lineage claim, dictionary parallel, historical allusion or proposed reading by another scholar is insufficient.
2. `figure_change` when identification of a figure or its depicted side has been changed. Keep figure identification separate from the fencer's own side.
3. `change` when the note and English together show an adopted textual correction or substitution. Count an adopted conjectural emendation even if its rationale is uncertain. This code identifies editorial action, regardless of whether the correction is justified.
4. `conjecture` for explicitly uncertain or unresolved reconstruction without clear adoption of a distinct source reading, including doubtful ellipsis, unspecified referents or competing repairs. A proposed typo rejected in favor of a lexical reading stays lexical.

For the first three codes add a German span and a dimension such as anatomy, action, ownership, side, height, object, preposition, term, verb, manner, ordinal, syntax or depicted_side. Record any other dimension with a concise identifier. If the note concerns several effects, mark the primary one and preserve alternatives in a private comment log.

For all remaining notes choose the most specific function.

- `policy` describes a global person or pronoun policy.
- `rewording` describes a deliberate grammatical or stylistic recast, including tense, polarity or voice, without textual repair.
- `variant` tracks differing verse versions, readings, layout, letterforms or repeated forms without importing another reading.
- `figure` identifies an image, reconciles alternative depictions or discusses mirroring without changing a textual locator.
- `mechanics` explicates how movement, contact or positioning works.
- `lexical` explains terminology, meaning, wordplay, historical usage or translation choice. Use this when a citation or technical explanation mainly supports a lexical decision.
- `citation` primarily locates a parallel, chapter, verse or boundary.

## Pilot and adjudication

Begin with the stepping clause in 1455 and the second opening instruction in 1159. Distinguish the printed wording, the translator's stated rationale, and the movement a practitioner might prefer. Never infer one from the other. Freeze pilot decisions, annotate the rest, hash both independent sheets and compare. Record whether code, span, dimension and interpretation agree. A human reader with fencing and language experience should adjudicate conflicts in a third file. Retain both original sheets and dissent. No training, score changes or exclusion decisions follow from this pass.
