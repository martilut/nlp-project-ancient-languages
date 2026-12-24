"""Paired chapter resampling of corpus chrF sufficient statistics."""
import numpy as np
from sacrebleu.metrics import CHRF


def compare(a,b,refs,groups,seed=42,draws=10000):
    if not len(a)==len(b)==len(refs)==len(groups) or len(set(groups))<2:
        raise ValueError('Paired predictions and at least two chapters required')
    if not isinstance(draws,(int,np.integer)) or isinstance(draws,bool) or draws<1:
        raise ValueError('A positive integer number of bootstrap draws is required')
    metric=CHRF()
    chapters=sorted(set(groups))
    def grouped(pred):
        # Private SacreBLEU interface, tested on 2.5.1 against corpus_score.
        stats=np.array(metric._extract_corpus_statistics(pred,[refs]))
        return np.stack([stats[np.array(groups)==g].sum(axis=0) for g in chapters])
    x,y=grouped(a),grouped(b)
    def score(stats):
        return metric._compute_score_from_stats(stats.tolist()).score
    def delta(weights):
        return score(weights@y)-score(weights@x)
    n=len(chapters)
    all_groups=np.ones(n,dtype=int)
    rng=np.random.default_rng(seed)
    boot=[delta(w) for w in rng.multinomial(n,all_groups/n,size=draws)]
    return dict(delta_chrF=delta(all_groups),draws=draws,seed=seed,
                interval95=np.percentile(boot,[2.5,97.5]).tolist(),
                without_chapter={g:delta(all_groups-w) for g,w in zip(chapters,np.eye(n,dtype=int))})
