# Historical Language Adaptation and Contextual Meaning Reconstruction in Early New High German: A Case Study of Fencing Treatises

**Primary objective · [Multi-reference evaluation](evaluation/multi-reference.md).** Test whether model rankings and adaptation gains hold across independent modern English translations of the same ENHG fencing passages. Preserve Garber-only scores as a separate baseline. A second independent reference is still needed.

Working paper proposal · 21 December 2026 · Literature and source inventories reviewed. Updated [baseline results](research/REVIEW.md) are available. Expert annotation and controlled adaptation are pending.

For current dataset counts, priorities and ownership, see the [research pipeline](PIPELINE.md). The inventories below document the original proposal.

## 1. Research problem

**Can an LLM learn enough Early New High German to translate unfamiliar texts into modern English and explain what an ambiguous fencing term means in a particular passage?**

A fencing master in Solothurn offered to teach a technique called *uffheben* in 1546. When Maciej Talaga searched German fight books, most occurrences he found described a mistake that left a fencer exposed. A system that simply returns the most frequent interpretation could mislead a researcher. But the contrast alone does not prove two word senses. The same movement might be useful in one situation and dangerous in another. The distinction matters for both translation and historical interpretation. [Original investigation](https://www.maxqda.com/blogpost/corpus-based-linguistic-research) · [1546 document, Appendix 1](https://www.sgg-ssh.ch/wp-content/uploads/2024/04/001_jaquet_artikel_szg_vol._73_2023_nr._2.pdf)

We propose to study how **learning the historical language** and **looking up evidence in other texts** affect this kind of judgment. Translation across whole passages gives us a broad measure of ENHG understanding. An expert-reviewed terminology study tests whether fluent translations preserve specialized meanings and whether the model can justify them. Fencing treatises supply the central historical problem and the main application.

The source language is Early New High German (ENHG, approximately 1350–1650). All translations and analyses are in modern English. Earlier, regional and later German varieties can provide additional examples, spelling variants and paraphrases. They remain auxiliary resources. We start with checked text. Handwriting recognition and reconstruction of missing text are separate research questions.

### What the researcher should receive

For a selected passage, return the original wording and folio or page, a faithful English translation, and a short explanation of disputed readings. Link each proposed sense to specific words in the passage and relevant occurrences elsewhere. Identify the actor, action, direction, timing and conditions where the source permits. Keep the author's statement, a commentator's interpretation and a modern practitioner's reconstruction distinct. Where evidence is insufficient, explain what remains unresolved.

## 2. Research questions and contributions

| Question | Comparison | Evidence of improvement |
|---|---|---|
| RQ1. Does continued pretraining on general ENHG improve translation of unfamiliar works? | Same model before and after historical adaptation, with no fencing supervision | More passages preserve essential meanings on independent fencing and general texts |
| RQ2. Does historical adaptation still help after learning from bilingual fencing passages? | Identical Meyer translation training with and without prior ENHG adaptation | Better transfer to other authors and witnesses without degrading general English translation |
| RQ3. Can the model recover an unfamiliar technical meaning from other texts? | Cross historical adaptation with retrieval on and off | More defensible readings, more relevant evidence and fewer unsupported details on held-out term families |

The intended contributions are a controlled LLM study, a documented ENHG–English passage evaluation set, and a smaller challenge set for historical terminology. A useful negative result would be that a model predicts ENHG words better after training but still confuses who performs an action, or that a simple concordance retrieves better evidence than an LLM.

## 3. What the literature establishes

### Historical language learning and translation

- [Volk et al. (2024)](https://aclanthology.org/2024.konvens-main.37.pdf) evaluated 201 sentences from ten letters against modern **German** references. Giving GPT-4 editorial lexical information in the prompt raised BLEU from 28.2 to 33.2. The open question for an untranslated passage is how to obtain relevant evidence without an editor supplying the answer.
- [Fischer and Volk (2025)](https://aclanthology.org/2025.mtsummit-1.16/) studied personal and place names in English and German translations of ENHG and Latin correspondence. English translation already has precedent. A technical action can require different renderings across contexts even when the same term recurs.
- [GHisBERT (2023)](https://aclanthology.org/2023.lchange-1.4/) examines historical German lexical similarity. [MacBERTh (2021)](https://aclanthology.org/2021.nlp4dh-1.4/) favored historical pretraining from scratch in its English experiments, while [historical Danish and Norwegian work (2024)](https://aclanthology.org/2024.lrec-main.431/) favored continued pretraining for sentiment and word senses. These encoder results motivate a direct generative translation test.
- [ACL 2025 research on language adaptation](https://aclanthology.org/2025.acl-long.1547/) shows why we must monitor English instruction following as well as historical text prediction. [MITRA-MT (2026)](https://aclanthology.org/2026.wmt-main.26/) combines historical pretraining, translation tuning and preference optimization at a much larger scale. Its comparison with MITRA-SFT isolates preference optimization. Our design isolates the contribution of continued pretraining.
- [Historical word sense disambiguation (2022)](https://aclanthology.org/2022.nlp4dh-1.16/) motivates a nearest-example baseline. [DWUG DE Sense](https://zenodo.org/records/14041715) informs sense annotation. [TermJudge](https://aclanthology.org/2026.wmt-main.6/) and [AttributionBench](https://aclanthology.org/2024.findings-acl.886/) motivate separate judgments of contextual meaning and evidence support.

### Fencing scholarship and Talaga’s method

[Talaga’s 2019 study of *schiessen*](https://www.researchgate.net/publication/339498961_Narodziny_zargonu_Rekonstrukcja_znaczenia_czasownika_schiessen_w_poznosredniowiecznym_niemieckim_technolekcie_szermierczym) combined linguistic, textual and physical analysis of manuscript 3227a. The [2020 Solothurn report](https://www.maxqda.com/blogpost/corpus-based-linguistic-research) describes searching spelling variants, coding weapon and situation, tracing collocations and comparing copies and translations. For example, *drei Stücke* led to passages involving *winden*, *wunder* and *leger*. Co-occurrence supplies leads for interpretation, not a definition.

The Bern investigation continued through [2021 presentations](https://www.archeologia.uw.edu.pl/en/conference-the-past-has-a-future-2021/), a [museum installation](https://www.hist.unibe.ch/ueber_uns/aktuell/ausstellung_alarm/index_ger.html), Jaquet’s 2023 edition of the petition and a [project archive](https://repository.dasch.swiss/dpe/projects/0850). We have not verified a public export of the original term annotations. [Talaga’s dissertation](https://repozytorium.uw.edu.pl/entities/publication/70ae96b1-f608-4f53-b288-729da98a7b63) lists a separate coding appendix for 3227a. Its contents and reuse rights remain unverified.

[Walczak](https://bop.unibe.ch/apd/article/view/8340) provides a framework for actors, roles, actions and intentions. [Burkart](https://bop.unibe.ch/index.php/apd/article/view/6987) explains the limits of reconstructing embodied skill from written instructions. Our reviewers should distinguish a physically plausible reconstruction from a reading supported by the words.

**Candidate gap.** The targeted review found no controlled study measuring whether modest ENHG adaptation and retrieval improve both English translation on independent fencing works and source-supported interpretation of unfamiliar terms. This remains a provisional novelty claim. The individual methods and the historical questions have substantial precedent.

## 4. Data we have located

| Source | Verified inventory | Role and limits |
|---|---|---|
| [ReF v1.0.2](https://zenodo.org/records/5793616) · [source inventory](data/ref-sources.csv) | Full archive checksum verified. 216 XML files. Halle and Bochum contain 3,107,196 XML token elements across 190 IDs, with 97 manuscript and 93 print sources. | Main monolingual adaptation corpus. Potsdam's 26 syntactic files share IDs with those sources. Inspect overlap before adding any text. Count model tokens after exclusions and tokenization. |
| [Joachim Meyer, 1570](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318) · [inventory](data/meyer-candidates.csv) | 742 candidate bilingual rows, 741 distinct German strings, approximately 94,917 German and 102,713 English words. Sword 306, dusack 179, rapier 231 and introductory material 26. | Candidate translation supervision from one printed work and one English translator. Rows 1126–1127 repeat the German. 107 rows exceed 200 German words. Check boundaries and omissions. |
| [Ringeck](https://www.wiktenauer.com/wiki/Sigmund_ain_Ringeck) and [Pseudo-Danzig](https://www.wiktenauer.com/wiki/Pseudo-Peter_von_Danzig) · [inventory](data/candidates.csv) | 16 Augsburg and 119 Kraków candidates. Existing English columns combine multiple witnesses. | Independent evaluation after checking each specific manuscript. An alternative English version overlaps 117 Kraków rows and is flagged as flawed. Do not count it twice. |
| [Goliath scans](data/goliath-folios.csv) | 95 linked sides in the longsword section, 92 marked proofread. [57r](https://www.wiktenauer.com/wiki/Page:MS_Germ.Quart.2020_057r.jpg) was visually checked. | Verify disputed readings, line breaks and illustrations. Proofread status alone does not establish a correct English interpretation. |

**877 candidate bilingual rows** is the inventory total. We have no independently adjudicated test set yet. The fencing sources are concentrated in sixteenth-century witnesses. Results from these alone cannot support claims about three centuries of German.

### General comparison texts and additional evidence

- [Oxford’s Luther edition](https://editions.mml.ox.ac.uk/editions/sendbrief/) has facing English in the [book PDF](https://users.ox.ac.uk/~fmml2152/Reformation/Luther1530-Sendbrief.pdf). The 2017 XML inspected was German only. Check PDF rights separately.
- [The Twelve Articles, 1525](https://germanhistorydocs.org/en/from-the-reformations-to-the-thirty-years-war-1500-1648/ghdi%3Adocument-4323) has corresponding article numbers but omissions in English. [Kottannerin’s memoirs](https://ghdi.ghi-dc.org/pdf/eng/Doc.1-ENG-Kottannerin_en.pdf) and [Staden’s travel account](https://en.wikisource.org/wiki/True_History_%28Hans_Staden%29) are leads for ReF IDs F022 and F234. Verify the precise extracts and modernize older English through human review.
- [Bullinger Digital](https://www.cl.uzh.ch/en/research-groups/texttechnologies/research/digital-humanities/Bullinger-Digital.html) offers correspondence and editorial material. [RIDGES](https://www.linguistik.hu-berlin.de/de/institut/professuren/korpuslinguistik/forschung/ridges-projekt/download-files/pubs/ridgesv9-2020-03.pdf/%40%40download/file/RidgesV9_2020-03.pdf) offers technical prose outside fencing. Select eligible ENHG texts and record mixed-language passages.
- [ReA, ReM and ReN](https://www.deutschdiachrondigital.de/) can supply historical or regional forms. Label language variety, date and source. Later German paraphrases and existing translations can help interpret independent examples. A similar spelling alone cannot establish meaning.

### Attribution and release

Credit the selected Meyer layers as Joachim Meyer, *Foundational Description of the Art of Fencing*, translated by Rebecca L. R. Garber, transcribed by Michael Chidester, HEMA Bookshelf, 2023. The [site templates](https://www.wiktenauer.com/wiki/Wiktenauer:License_Templates) indicate CC BY 4.0 for those layers and CC BY-NC-SA 4.0 for the selected Ringeck and Pseudo-Danzig credits. ReF's bundled license says CC BY-SA 4.0 while its Zenodo API metadata says CC BY 4.0. Preserve the archive terms and clarify discrepancies before distributing adaptations.

Track scan, transcription, translation, commentary and contributor permissions separately. Release compatible layers with attribution and modification notes. Where redistribution is unclear, publish permitted locators, code and metadata. The current CSV files are inventories. They contain no complete bilingual corpus.

## 5. Building the evaluation set together

### Whole-passage translation

1. **Start with six development passages.** Choose four fencing passages, including two the fencing researcher finds difficult, and two general ENHG passages. Record what makes them difficult, try the annotation guide and measure review time. Keep these out of the final test.
2. **Audit Meyer before tuning.** Sample ten rows per weapon section across lengths. Mark exact correspondence, split or merged passages, additions, omissions, unclear sources and disputed terminology. A proposed planning threshold is 24 of 30 usable without substantial retranslation. If fewer qualify, repair alignment before tuning and report the yield.
3. **Build an external pilot test.** Aim for 20 fencing passages outside Meyer and 20 general passages across several works. Sample independently of model errors, preserving dates, region, genre, medium and surrounding context. Record both composition and witness dates. Treat these numbers as pilot targets. Expand only after estimating how many independent works and disagreements we have.
4. **Create English references.** A qualified ENHG reader translates the specific source before seeing existing translations or model suggestions. The fencing researcher checks the technical consequences. Mark essential claims and acceptable alternatives in advance. Flag unresolved or image-dependent material. Record excluded items and reasons. A second qualified reader independently reviews a subset across sources to measure agreement. Confirm who can cover the language review before scaling.

### Ambiguous terminology challenge

Aim for **20–50 distinct term families if supported by the corpus**. This is a feasibility target. Many occurrences of the same term provide context without increasing the number of independent terms. Keep deliberately difficult cases separate from the ordinary passage sample.

| Starting point | Evidence and question |
|---|---|
| *winden* | In the 135 Augsburg/Kraków rows, a search for forms beginning with *wind-* matched 7 and 25 rows respectively. Inspect all 32 for genuine variation and repeated verses. |
| *uffheben* | Exact spelling absent from those 135 rows. Seven Kraków rows contain *heb* forms. Verify variants and expand into wrestling and other weapons before claiming a replication. |
| *schiessen*, *vor*, *Ochs*, *Pflug* | Candidates for everyday versus specialized meanings. Confirm that contrasting readings occur in the collected sources. Avoid inventing ambiguity for familiar technical labels. |
| *drü stuck vor dem mann* | Phrase-level interpretation. Test whether retrieved parallels help explain the 1546 petition while keeping the inference distinct from its wording. |

For each occurrence, mark the original span, spelling variants, candidate meanings, speaker or actor, weapon, action, conditions, whether the author recommends or criticizes it, supporting passages and remaining uncertainty. A change in the author's judgment need not imply a change of sense. If reviewers find only one meaning, retain the term for translation or evidence retrieval and remove it from the ambiguity score.

### Preventing leakage

Group copies, editions, shared verses, translations and close paraphrases by textual family before splitting. Use normalized character n-grams to find overlap, then inspect candidate matches. Remove evaluation families from adaptation, tuning, prompts and retrieval. Keep normalized forms alongside originals. Record known online translations and acknowledge possible base-model exposure.

For the terminology test, group spelling variants under one lemma or phrase. Distinguish **new contexts for seen terms** from **terms withheld from supervised examples**. For the latter, remove labeled examples of that family from training and demonstrations. Check and report occurrence in monolingual training. Retrieval may intentionally supply independent uses of the same term. Never supply the target's own translation, editorial answer or a copy of the test passage. Reserve independent evidence sources before tuning.

## 6. Experiments

Use one multilingual instruction-following LLM that can run within the available compute budget. Freeze the initial checkpoint, prompt template, decoding settings and evaluation set. Record model and tokenizer revisions, seeds, token counts, hardware and compute. Begin with prompting and retrieval. Start training only after the external references and evaluation rubric are usable.

### A. Does ENHG learning transfer to translation?

Continued pretraining (CPT) teaches the model to predict text in the historical corpus. Supervised fine-tuning (SFT) teaches it to produce English from paired source passages.

| Run | General ENHG CPT | Meyer translation SFT | Purpose |
|---|---|---|---|
| A0 | No | No | Direct translation baseline |
| A1 | Yes | No | Transfer from general historical language learning |
| A2 | No | Yes | Effect of bilingual fencing examples |
| A3 | Yes | Yes | Additional benefit of adaptation before translation tuning |

A1 versus A0 tests transfer without project-provided fencing supervision. A3 versus A2 tests the benefit of CPT given the same bilingual examples. A3 versus A1 measures the added value of supervised translation. Report general and fencing results separately. Add a few-shot baseline using development examples only.

Start with a short pass over eligible ReF surface text. Track held-out ENHG loss, English instruction following and translation quality. If performance degrades, test mixing English into training. Give each condition the same development search budget. For promising gains, repeat with multiple seeds and compare with equal-token modern German exposure to control for additional updates.

### B. Can the model find and interpret unfamiliar meanings?

| Run | Model | Independent ENHG examples |
|---|---|---|
| B0 | A0 | None |
| B1 | A1 | None |
| B2 | A0 | Retrieved |
| B3 | A1 | Same retrieved examples as B2 |

B3 versus B2 isolates adaptation with evidence fixed. B3 versus B1 isolates retrieval for the adapted model. Compare the retrieval gain with B2 versus B0 to see whether adaptation changes how effectively the model uses examples. Repeat on A2 and A3 only if supervised term exposure can be controlled.

1. Search original and variant forms with a concordance. Compare exact lookup, character n-gram retrieval and nearest contextual examples. Record misses and inspect spelling variants.
2. Fix the retrieval system on development questions. Provide both models with identical ranked passages, locators and context budgets. Use a most-frequent-sense baseline where training labels exist. For unseen terms compare with the nearest eligible example.
3. Request an English translation, candidate readings, evidence for and against the preferred reading, and unresolved details. Check citations against the actual source spans. A useful explanation can conclude that the available evidence is insufficient.

### C. Optional test of competing commentaries

Where substantially the same verse survives with different glosses, present the verse alone, then separately with gloss A and gloss B. Ask for the verse translation and the commentator's added interpretation in separate fields. This is the one condition where a target gloss is deliberately supplied. If a gloss identifies an actor left implicit in the verse, the explanation should credit that commentator.

Start with [four paired leads](data/README.md) and the [Schaydelhaw comparison](https://www.wiktenauer.com/wiki/Case_Study%3ASchaydelhaw). Verify the German wording first. If variant wording changes the question or too few pairs survive, use a small qualitative case study. The [earlier gap review](research-gap.md) gives the full protocol.

## 7. Evaluation and interpretation

| Outcome | Measurement |
|---|---|
| English translation fidelity | Primary translation measure is the share of passages preserving all premarked essential meanings without a material contradiction. Record actor reversals, timing, negation, omissions and additions. Report chrF and optionally BLEU as secondary diagnostics. |
| Contextual meaning | Primary terminology measure is the proportion of acceptable readings per term family, averaged equally across families. Also report occurrence-level scores, seen versus withheld families and the number of independent terms. |
| Search quality | For queries with judged evidence, report whether a relevant passage appears in the top results and how often the system finds nothing. Separate retrieval failure from misuse of correct evidence. |
| Attribution and uncertainty | Count supported, contradicted and unspecified claims, correct attribution to commentary, unsupported details and justified abstentions. Report answer coverage and retention of explicit facts to detect excessive hedging. |
| Language learning | Report ENHG validation loss alongside English generation quality. Lower loss alone is insufficient evidence of better translation. |

Randomize outputs and blind reviewers to the system. Keep pre-adjudication judgments, report agreement and describe contested examples. Count paired corrections and regressions by work. With enough independent data, estimate uncertainty by resampling textual families for translation and term families for terminology. With only a few works, report descriptive results and avoid claims about all ENHG.

## 8. Deliverables and decisions

| Proposed record | Core fields |
|---|---|
| `works.csv` | Work, witness, family, date, region, genre, URL, edition and rights by layer |
| `passages.jsonl` | Passage ID, folio, original, optional normalization, context, split, English references and essential meanings |
| `terms.jsonl` | Term family, span, variants, candidate senses, technical relations, alternatives and uncertainty |
| `evidence.jsonl` | Query, evidence work and locator, relevance, supported claim and source layer |
| `judgments.jsonl` | Anonymous output, reviewer, error type, severity, support, disagreement and resolution |

**First milestone:** six jointly reviewed passages, the Meyer audit, a concordance of the 32 *wind-* matches and a direct LLM baseline. The NLP researcher prepares sources, splits and experiments. The fencing researcher selects disputed readings and reviews technical consequences. Confirm ENHG language expertise independently. If expert references are unavailable, limit conclusions to alignment and retrieval feasibility.

**If ambiguity is rare**, retain whole-passage translation as the broad evaluation and publish the verified term cases as a focused analysis. If sufficient contrasts exist, make the terminology challenge a co-primary result. If model gains appear only on Meyer, limit the claim to that author. Avoid enlarging the benchmark by counting alternate editions as independent examples.

**Extensions after the main study:** compare mixed-period, chronological and reverse-order adaptation with equal token budgets and equal final ENHG exposure. Test historical dictionaries and normalized spelling as extra context. Evaluate synthetic English generated from ENHG as forward self-training, keeping synthetic material out of human references. Graph retrieval, handwriting recognition and masked-text restoration can be investigated separately if the error analysis warrants them.

**Publication fit:** [NLP4DH at ACL 2027](https://2027.aclweb.org/program/workshops/) is the leading candidate. GEM may fit a paper centered on evaluation and LAW one centered on annotation. ENHG falls outside [ALP 2027’s stated period](https://www.ancientnlp.com/alp2027/). Confirm the relevant call before submission.

## Supporting research in this repository

- [Training data audit and adaptation literature](adaptation-review.md) — source checks, rights, methodological precedents and extraction commands.
- [Talaga and related research](talaga-literature.md) — Solothurn follow-up, dissertation appendix, historical methods and search limits.
- [Earlier gap analysis](research-gap.md) — commentary comparison and possible failure cases.
- [Fencing dataset audit](data/README.md) and [scan feasibility](data/recognition.md) — source links and known alignment problems.
- Inventory scripts for [ReF](data/ref_inventory.py), [Meyer](data/meyer_inventory.py) and [Ringeck and Pseudo-Danzig](data/inventory.py).
