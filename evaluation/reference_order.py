"""Order sensitivity for an already aligned panel. No data loading or split access."""
from sacrebleu.metrics import CHRF


def panel_chrf(predictions, references, *, word_order=0):
    """Use frozen, unique lineage IDs as keys. Supply aligned streams, including failures."""
    if len(references) not in (1, 2) or not predictions:
        raise ValueError("Expected predictions and one or two reference streams")
    if any(not isinstance(key, str) or not key.strip() for key in references):
        raise ValueError("Missing lineage ID")
    if any(not isinstance(text, str) for text in predictions):
        raise ValueError("Use an empty string for a failed prediction")
    order = sorted(references)
    streams = [references[key] for key in order]
    for stream in streams:
        if len(stream) != len(predictions) or any(
            not isinstance(text, str) or not text.strip() for text in stream
        ):
            raise ValueError("Incomplete panel")
    metric = CHRF(word_order=word_order)

    def score(refs):
        return metric.corpus_score(predictions, refs).score

    return {
        "order": order,
        "primary": score(streams),
        "reversed": score(streams[::-1]),
        "individual": {key: score([references[key]]) for key in order},
    }
