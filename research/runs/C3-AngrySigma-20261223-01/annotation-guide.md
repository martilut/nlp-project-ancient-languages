# C3 · How to annotate one fencing action

Use one record for each expression in its local event. If the same expression recurs with a different actor or phase, start another record. Save a first reading from the German before opening any candidate translation, parallel text, reference or editorial note.

## First reading

Use the fields in the [shared review packet](../../../evaluation/expert_annotation.py). Keep filled worksheets private. For this pilot, record the source span alongside each item as in [spans.csv](spans.csv). Count Unicode characters from zero, including punctuation, with an exclusive end offset. Preserve the source spelling.

| Field | What to record | Common pitfall |
|---|---|---|
| Actor | Identify the instructed fencer, opponent, implement or other subject for each verb. | A change of subject inside a clause can shift whose limb moves. |
| Action | Pair each participant with its movement. Distinguish an intended action from one that happens. | Joining an initial threat to a later response can give the right verb to the wrong actor. |
| Direction | Give the moving part, path, side and target when specified. State whose left or right. | The motion of a hilt can differ from the motion of the blade. |
| Timing | Identify the trigger, simultaneity, sequence or condition. Record unspecified timing explicitly. | A perceived intention can trigger a response before contact. |
| Sense | Give a brief reading of the marked expression in this event. | A familiar spelling alone cannot establish a technical meaning. |
| Evidence | Quote the shortest supporting target phrase verbatim. Say which claim it supports. | A quotation can be exact and irrelevant. A parallel can support an analogy without being a target quotation. |
| Editorial | Record proposed repairs and any supplied wording separately. | Silently fixing a typo breaks the quotation check. |
| Uncertainty | Give alternatives and say what evidence would distinguish them. | A confident answer can still lack textual support. |

For each claim distinguish explicit wording, inference from nearby clauses, analogy with a parallel and reconstruction requiring extra assumptions. Keep conflicts unresolved when the text cannot settle them.

## Worked example

Consider this invented instruction in modern English.

> As your partner raises the staff, step to your own left and lower the tip.

Mark **as**. The partner raises the staff. The instructed reader steps left while the staff rises. The moving tip goes down. The clause beginning with “As” supports overlap. It gives no distance or foot choice.

For an answer that correctly identifies the actors, the step and the overlap but assigns left to the partner, award 1 for sense, 1 for actor and action, 0 for direction and 1 for timing. The total is 3/4. Record any invented foot choice separately. A quotation can pass even when direction fails.

## Paired review

1. Have each reader record the event independently. Prepare an acceptable range of readings before seeing answers.
2. Present pairs in shuffled order under anonymous labels. The pilot combines actor and action into one check. Score the same event throughout. Follow the [scoring conventions](protocol.md#scoring-conventions) for the other three checks.
3. Give one point for each supported check. Record a missing detail, a contradiction and an unresolved reading separately even when each receives zero. Mark unsupported additions separately. Verify a nonempty quotation by an exact substring search in the target.
4. Save the scores and reasons before revealing identities or references. A second reviewer should score independently before discussing differences. Record disagreements with the provisional key, reference and editorial notes without rewriting the original scores.

The model schema combines actor and action and asks for confidence. Editorial comments belong to the reviewer. An independent specialist should adjudicate disputed readings. The [candidate IDs](selection.csv) are for later approval only. Keep test text and test predictions out of this pilot.
