"""Verify manual transcriptions against numeric sequences in pinned primary PDFs."""

from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import pymupdf

# One-based PDF page, not printed folio number. Preserve precision as printed.
# Where a table header gives DEa then DEr, keep both columns to guard against swaps.
RIDGES = "41,857 9,712 9,587"
ANSELM = "233,947 45,996 45,999"
CHECKS = {
    "W18-3403": [(2, "T1 splits", ANSELM, RIDGES)],
    "Bollmann2018": [
        (54, "T3.1 splits", ANSELM, RIDGES),
        (70, "T3.2 train types", "233,947 24,915 6,517", "41,857 9,698 7,210"),
        (71, "T3.3 train identity and modal", "29.58 94.36", "43.80 95.55"),
        (139, "T7.1 dev mapper, all, SMT+LM, ensemble, oracle",
         "83.48 82.51", "88.26 87.27", "86.63 88.88", "89.31 88.51", "95.46 96.41"),
    ],
    "N19-1389": [
        (4, "T1 splits", ANSELM, RIDGES),
        (5, "T2 identity, lookup, Tang", "30.63 44.36", "83.86 82.15", "89.64 88.22"),
        (6, "T3a error-only CER lookup, Tang", "0.41 0.31", "0.38 0.27"),
        (9, "T5 lookup + Tang", "89.74 88.45"),
    ],
    "appendix_tab6": [
        (1, "T6 Norma, SMT+LM, NMT1, NMT2, 1k and 25k",
         "1,000 61.27 73.62", "25,000 78.31 84.08",
         "1,000 58.60 75.04", "25,000 81.25 85.86",
         "1,000 52.74 60.61", "25,000 78.45 83.75",
         "1,000 55.72 65.27", "25,000 78.09 84.24"),
    ],
    "D19-6112": [
        (2, "T1 dev", "45,996", "9,712"),
        (5, "T2a DER", "56.72 65.05 63.79 60.25 64.49"),
        (5, "T2b DER", "65.05 73.62 75.04 60.61"),
    ],
    "2020.coling-main.89": [
        (3, "T1 splits", ANSELM, RIDGES),
        (4, "T2 Anselm then Ridges", "89.02 89.1 89.27 89.29", "86.33 83.65 87.97 89.01"),
        (8, "T4 MD then reranking DEr DEa", "89.29 89.01", "0.2 89.84 90.95", "0.25 89.64 91.81"),
        (13, "T6 thresholds DEr DEa", "0 89.00 89.29", "0.2 89.84 90.95", "0.25 89.64 91.82"),
    ],
    "2024.konvens-main.37": [
        (3, "German panel", "10 201"),
        (5, "T3 per-letter BLEU", "28.2", "29.5", "33.2", "51.9"),
        (6, "English mixed sample and scores", "61", "23.2", "46.3", "25.4", "48.2"),
    ],
    "2025.mtsummit-1.16": [(4, "T1 name pilot", "68 52 48", "25")],
}


def verify_sequences(text, expected):
    numbers = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", text)
    start = 0
    for series in expected:
        values = series.split()
        for i in range(start, len(numbers)):
            if numbers[i:i + len(values)] == values:
                start = i + len(values)
                break
        else:
            raise ValueError(f"missing or out-of-order anchor {series}")


def audit(folder):
    pins = json.loads(Path(__file__).with_name("sources.json").read_text())
    output = {}
    for key, checks in CHECKS.items():
        name = "histnorm/" + key + ".pdf"
        data = (folder / name).read_bytes()
        if sha256(data).hexdigest() != pins[name]["sha256"]:
            raise ValueError(f"PDF mismatch for {key}")
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            output[key] = []
            for page, label, *series in checks:
                try:
                    verify_sequences(doc[page-1].get_text(), series)
                except ValueError as exc:
                    raise ValueError(f"{key} {label}: {exc}") from exc
                output[key].append(dict(page=page, label=label, numeric_anchors=series))
    return output


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2, sort_keys=True))
