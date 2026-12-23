"""Surface evidence is a review aid. Ambiguity is adjudicated by people."""
from .failure_detection import tokens

TERMS={'sterck','sterckh','winden','ochs','zornhauw','ort','pflug','hauw','oberhauw'}


def candidates(source):
    return sorted(set(tokens(source)) & TERMS)
