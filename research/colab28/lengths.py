"""Measure generated tokens only, including the first EOS."""


def generated_length(ids, eos):
    stops = set(eos if isinstance(eos, (tuple, list)) else [eos])
    return next((i for i, t in enumerate(ids, 1) if t in stops), len(ids))
