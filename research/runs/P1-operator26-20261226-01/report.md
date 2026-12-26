# P1-operator26-20261226-01 · Witness boundaries and transcription losses

26 December 2026 UTC · private preparation for P1 · exploratory audit, partial · base 3b654b20ec321212f77495286b72706e420e2a26

## Decision

Keep all 135 candidate pairs out of scoring, training and retrieval. The frozen inventory reproduces exactly, yet its extraction can remove meaningful letters. Review the four continuations below as units before commissioning blinded translations. Keep all four within one related Liechtenauer tradition for any future split. An individual row is a table alignment, sometimes only part of a gloss.

## Witness and translator audit

* [Ringeck revision 166314](https://www.wiktenauer.com/index.php?oldid=166314#LSAugsburg105). The 16 selected rows cover four folio sides of the 1553 Augsburg Rast Fechtbuch, Reichsstadt Schätze 82, transcribed by Werner Ueberschär. Christian Trosclair's 2015 English text draws on five versions. These are selected witnesses of the gloss, with no inference about the time or location of composition.
* [Pseudo-Danzig revision 168409](https://www.wiktenauer.com/index.php?oldid=168409#LSKrakow121). The 119 selected rows cover 91 sides of Goliath, MS Germ.Quart.2020, dated 1535–40 in the table, transcribed by Michael Chidester. Each row/side association matched the [Goliath locator inventory](../../../data/goliath-folios.csv). Cory Winslow's English combines versions. Neither the manuscript's current library nor the translator's residence establishes dialect.
* A potential alternative has a provenance conflict. [The column header](https://www.wiktenauer.com/index.php?oldid=168409#LSRasmusson0) describes Mike Rasmusson's translation as specific to Kraków and flags quality issues. The page history narrative mentions occasional use of Rome. [Rasmusson's own page](https://schielhau.org/goliath.html) identifies a different transcript by Grzegorz Zabinsky and revisions in 2005. 117 of the 119 selected Kraków rows have at least 50 alphabetic characters in this alternative column. Rows 29 and 122 fall short. This is coverage by table position only. Obtain the revision, source-variant log, independent review and terms before any pairing.
* The four selected columns' credits display CCBYNCSA30 graphics linked to the [site template guide](https://www.wiktenauer.com/wiki/Wiktenauer:License_Templates). Follow the separate [project attribution and restrictions](../../../data/README.md) and recheck license versions with the site before distributing derivatives. The Rasmusson credit displays GPLv3 and the Rome transcription is marked copyrighted. No license is inferred from graphic names, and there is no new permission or image review here.

## Extraction risks

The [inventory parser](../../../data/inventory.py) ignores line breaks and superscript contents. Across Kraków, 74 HTML breaks in 38 rows join letters directly in the extracted stream. Plain superscripts containing letters lose 32 alphabetic characters in 16 segments across ten rows. The union is 42/119 rows. Augsburg had zero hits under these two narrow checks. The short German row 115 has 47 letters versus 71 in English, so the 50-letter rule removes a continuation. Treat breaks as candidate boundaries and preserve separate diplomatic and expanded layers with anchored notes. Automatic insertion of spaces or restoration of all superscripts could introduce errors. The test counts adjacency and dropped characters, without deciding editorial intent. See [row IDs and hashes](stats.json).

## Proposed reading windows

Each window runs from one DEV-02 lead to the next, stopping before empty trailing Kraków rows. These are maximum contexts for inspection. Dots in page labels mark section subdivisions. Check the scan before affirming a reading. No image-based verification was performed here.

| Topic | Augsburg rows and labels | Kraków rows and labels | Distinction for blind review |
|---|---|---|---|
| Cut transition | 105, 13r.4–13v.1 | 121–122, 57r–58r | Both openings address turning the cut. In 105 the gloss specifies the moving foot. Separate the alternate entry in 122 before transferring footwork or laterality. |
| Two hangings | 106, 13v.2 | 123, 59r | Distinguish the starting point in the verses from the glosses. Kraków explicitly names a guard. A shared guard label should not be supplied to both verses by default. |
| Sprechfenster | 107–115, 13v.3–14r.4 | 124–126, 60r–61r.2 | Restore the short final locator to the inspection queue. Separate initial contact from contingencies and alternate stances. |
| Closing teaching | 116–121, 14r.5–14v.3 | 127–133, 61v–70v | Mark verse, mnemonic counts and expanded techniques separately. Verify the locator jump from 63r.2 to 70r before treating the passage as continuous. |

All four Kraków starting rows trigger the break check. For a first case, mark German boundaries in Augsburg 105 and Kraków 121–122, including the superscript in 122. Two readers should independently identify actor, contact, side, foot, direction, edge, point and evidence span for each witness. They should record unstated details explicitly and translate before seeing other versions. Retain disagreements for adjudication. This audit inspected the source tables and cannot count as a blinded witness translation.

## Reproduce

Question and stop rule for this diagnostic were to reconcile the pinned inventories and inspect candidate contamination and boundaries within these two pages. No model, test access, paid resources or scores. Use one CPU process, Python 3.12 standard library. The project full-page links returned 403 during this pass. The public parse API returned both pinned revisions. A mismatch stops the audit. Temporary JSON belongs outside Git.

```bash
d=data/local/p1
p=research/runs/P1-operator26-20261226-01
mkdir -p "$d"
for i in 166314 168409; do
  curl -fsSL "https://www.wiktenauer.com/api.php?action=parse&oldid=$i&prop=text%7Crevid&format=json" -o "$d/$i.json"
done
python3 "$p/p1_audit.py" "$d" | diff -u "$p/stats.json" -
python3 -m unittest discover -s "$p"
```

The parser rebuilds both private [review hashes](../../../data/expanded-output.sha256) in memory. It emits only metadata. Source credits and gloss distinctions were manually reviewed. Independent checking, source authorization, witness translations and integration remain pending.

Board conditions: study
