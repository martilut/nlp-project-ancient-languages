"""Paired chapter resampling of corpus chrF sufficient statistics."""

import numpy as np
from sacrebleu.metrics import CHRF


class ChapterSamples:
    """One draw matrix shared by every system and reference condition."""

    def __init__(self, groups, seed=42, draws=10000):
        if len(set(groups)) < 2:
            raise ValueError("At least two chapters required")
        if not isinstance(draws, (int, np.integer)) or isinstance(draws, bool) or draws < 1:
            raise ValueError("A positive integer number of bootstrap draws is required")
        self.chapters = sorted(set(groups))
        self.groups = np.asarray(groups)
        self.seed, self.draws = seed, draws
        n = len(self.chapters)
        full = np.ones(n, dtype=int)
        boot = np.random.default_rng(seed).multinomial(n, full / n, size=draws)
        # Repeated chapter multisets have identical scores. Keep the original
        # draw order and multiplicity when reconstructing the paired samples.
        weights = np.vstack([full, full - np.eye(n, dtype=int), boot])
        self.weights, inverse = np.unique(weights, axis=0, return_inverse=True)
        self.inverse = inverse.ravel()

    def scores(self, predictions, streams):
        if (
            len(predictions) != len(self.groups)
            or not streams
            or any(len(s) != len(predictions) for s in streams)
        ):
            raise ValueError("Paired predictions and aligned references required")
        metric = CHRF()
        # SacreBLEU 2.5.1 internals, checked against materialized corpus_score.
        stats = np.asarray(metric._extract_corpus_statistics(predictions, streams))
        grouped = np.stack([stats[self.groups == g].sum(axis=0) for g in self.chapters])
        scores = [
            metric._compute_score_from_stats(row.tolist()).score for row in self.weights @ grouped
        ]
        return np.asarray(scores)[self.inverse]

    def summarize(self, deltas):
        end = 1 + len(self.chapters)
        return {
            "delta_chrF": float(deltas[0]),
            "draws": self.draws,
            "seed": self.seed,
            "interval95": np.percentile(deltas[end:], [2.5, 97.5]).tolist(),
            "without_chapter": dict(zip(self.chapters, deltas[1:end].tolist())),
        }


def compare(a, b, refs, groups, seed=42, draws=10000):
    """C4 single-reference interface, reporting b minus a."""
    samples = ChapterSamples(groups, seed, draws)
    return samples.summarize(samples.scores(b, [refs]) - samples.scores(a, [refs]))
