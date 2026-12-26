# P4-operator26-20261226-01 · Does the Solothurn list identify three actions?

26 December 2026 UTC · exploratory historical evidence audit · base 3b654b20ec321212f77495286b72706e420e2a26 · desk study complete, expert interpretation open

## Finding

The 1546 course list supports a count of three techniques in relation to another person. **Which three remains unresolved.** A Kraków gloss is a concrete candidate parallel for the triad of hewing, slicing and thrusting. A translation that silently inserts that triad into the ordinance would turn a cross-text hypothesis into an asserted instruction. Preserve the count and interpersonal relation, keep the specific moves in a separately labeled note, and allow abstention on their identity.

## What the sources establish

* [Daniel Jaquet (2023), pp. 123–124, Appendix I](https://www.sgg-ssh.ch/wp-content/uploads/2024/04/001_jaquet_artikel_szg_vol._73_2023_nr._2.pdf#page=13) explicitly standardizes Charles Studer's SSRQ SO I/2 edition (1987, pp. 373–374). Paragraph numbers are editorial. Article 2 lists the curriculum, without an explicit winding stem. The juxtaposition of lifting and laying down supports only broad action vocabulary. In article 6 a related laying-down form describes weapon handling in a penalty rule. That context makes a safety reading plausible in article 6. It cannot settle the technical reading in article 2.
* [The HROARR version](https://hroarr.com/article/fechtordnung-of-the-city-of-solothurn/) also cites Studer. Treat both as one source family. [The Fencing Guild Sources index](https://longsword.academy/sources/en/p074/) suggests a mandate-book locator, pp. 358 onward, and flags an uncertain reading of the heading. Reconcile the archival description and image with the institution before relying on its transcription. No manuscript autopsy or independent translation is claimed.
* [Talaga's MAXQDA account (2020), figures 1–4](https://www.maxqda.com/blogpost/corpus-based-linguistic-research) uses contextual coding of actions and two-step co-occurrences. Our small audit checks whether analogous leads appear in the project's fixed columns. The original source set, codebook and complete annotations were unavailable. The [DaSCH project](https://repository.dasch.swiss/dpe/projects/0850) and its public metadata endpoint timed out from this environment. No file-level availability, annotation license or absence of materials is inferred.
* [Talaga's 2023 doctoral record](https://repozytorium.uw.edu.pl/entities/publication/70ae96b1-f608-4f53-b288-729da98a7b63) explicitly marks closed access. Appendix I is catalogued as coding for the Zettel+ material in 3227a. Its content and permissions remain unverified. It cannot be substituted for the Bern annotations. The [2019 lexical study](https://www.researchgate.net/publication/339498961_Narodziny_zargonu_Rekonstrukcja_znaczenia_czasownika_schiessen_w_poznosredniowiecznym_niemieckim_technolekcie_szermierczym) concerns a different verb in 3227a, retained as a bibliographic lead from the [prior review](../../../talaga-literature.md).
* [Rainer Leng, KdiH 38.1.4](https://www.kdih.badw.de/datenbank/handschrift/38/1/4) lists 3227a around 1389 on the evidence of a date table at 83v, places its origin tentatively in Silesia and locates the first long-sword treatise at 13v–40r. [Eric Burkart, pp. 131–133](https://mittelalter.hypotheses.org/files/2020/10/07_Burkart_Informationsverarbeitung_durch_autographe_Notizen_09102020.pdf) documents irregular gatherings, additions and removals. [Talaga's November 2026 article](https://bop.unibe.ch/apd/article/view/11211) argues for a pre-1400 origin through comparison with poetic traditions. Use multiple dating claims. The calendar is insufficient for assigning an exact year to every phrase or a named author to the whole codex.
* [KdiH 38.1.3](https://kdih.badw.de/datenbank/handschrift/38/1/3) places Goliath broadly in southern Germany, about 1530–1540, citing an alternative earlier estimate. Kraków is its later repository. [Provenance records](provenance.csv) separate event place, proposed copying region, storage city and source layer. These entries cannot support a geographic effect estimate, and two records for one manuscript must never count as two witnesses.

## Direct checks and counterexamples

I replicated the three earlier pattern counts in the frozen 16 Augsburg and 119 Kraków source rows. After inspecting variants I expanded the spellings and allowed a one-token gap. These are exploratory search features with no ground-truth labels. Each German row counts once per feature. Related rows and repeated verses are dependent.

| Feature | Augsburg / 16 | Kraków / 119 |
|---|---:|---:|
| Exact petition lifting spelling | 0 | 0 |
| Broad lifting-stem match | 0 | 7 |
| Introductory formula among those hits | 0 | 2 |
| Winding stem at a word start | 7 | 25 |
| Three immediately before pieces | 0 | 0 |
| Three within zero or one intervening token of pieces | 0 | 1 |
| Three immediately before wonders | 2 | 1 |
| Either triad candidate plus winding stem within ±10 tokens of numeral | 1 | 2 |
| Same with ±20 tokens | 2 | 2 |
| Either candidate with all three action spellings within the next 20 tokens | 0 | 2 |

[The key parallel at Kraków 24](https://www.wiktenauer.com/index.php?oldid=168409#LSKrakow24) spans 14r.2–14v.1. The numeral has a marked final vowel and an intervening adjective separates it from the noun. The gloss lists the three actions in relation to winding. [Kraków 127](https://www.wiktenauer.com/index.php?oldid=168409#LSKrakow127), 61v–62r.1, links the alternative noun to the same set in a different order. A superscript omitted by the inventory parser changes the spelling of one action. The script explicitly includes this reduced spelling for detection. Inspect the superscript before citing the reading. [Augsburg 116](https://www.wiktenauer.com/index.php?oldid=166314#LSAugsburg116) shares a verse with 127. [Augsburg 121](https://www.wiktenauer.com/index.php?oldid=166314#LSAugsburg121) enters only with the wider proximity threshold. A zero from a short window can miss a meaningful relation.

The seven broad lifting hits include introductory formulas in Kraków 18 and 60. [Kraków 85](https://www.wiktenauer.com/index.php?oldid=168409#LSKrakow85) describes an opponent raising a sword before a potential attack. Role and timing matter. Neither a formula nor a tactical opening provides an automatic gloss for a taught skill. A sensitivity check treating HTML line breaks as spaces left all listed row sets unchanged. Further variants, editorial additions and other weapon contexts could change these findings.

## Reproduce and adjudicate

One CPU process with Python 3.12 and PyMuPDF 1.26.7. Stop on any pinned input mismatch. No model, prompts, paid resources, Meyer partitions, training or retrieval index. The analysis only counts spellings in the approved descriptive inventory. The [transcription credits](../../../data/README.md) apply. No text, translations, scans or restricted annotations are distributed.

```bash
d=data/local/p4
p=research/runs/P4-operator26-20261226-01
mkdir -p "$d"
for i in 166314 168409; do
  curl -fsSL "https://www.wiktenauer.com/api.php?action=parse&oldid=$i&prop=text%7Crevid&format=json" -o "$d/$i.json"
done
curl -fsSL 'https://www.sgg-ssh.ch/wp-content/uploads/2024/04/001_jaquet_artikel_szg_vol._73_2023_nr._2.pdf' -o "$d/jaquet.pdf"
python3 "$p/p4_audit.py" "$d" | diff -u "$p/stats.json" -
python3 -m unittest discover -s "$p"
```

[Audit](p4_audit.py) contains exact forms and token rules. [Counts and locators](stats.json) include the Jaquet digest. The two candidate pool digests use [the existing manifest](../../../data/expanded-output.sha256). Interpretation, catalogue entries and access status are manual findings.

For independent review, show article 2 alone first, then the whole ordinance, then the parallels, masking modern English throughout. Ask two readers which details are textually required, plausible or unsupported at each step. Retain the null possibility that the triad is unrelated. Do not combine 24 and 127 as independent sources. Require a second securely located witness outside this textual family before advancing any regional claim. Source review, expert checks and integration remain pending.

Board conditions: study
