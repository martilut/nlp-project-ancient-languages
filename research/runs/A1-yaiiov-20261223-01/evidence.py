"""Reference notes, cross-witness locators and near-repeat sensitivity."""

import json
import re
from collections import Counter, defaultdict

from lxml import html

from corpus import LOCAL, RAW, compact, plain, save

# Manually selected, non-exhaustive examples. Verify that every note still exists.
REVIEW = {
    949: (271, "figure side", "left to right in drawing"),
    992: (290, "object", "head interpreted as pommel"),
    1064: (321, "figure side", "right to left in drawing"),
    1072: (323, "direction", "left arm to right arm"),
    1159: (354, "other witness", "reading follows Lund for a disputed clause"),
    1248: (391, "preposition", "probable misprint proposed"),
    1285: (404, "actor", "ownership of cut corrected"),
    1356: (415, "actor", "ownership of Arch reconsidered"),
    1364: (419, "actor", "ownership of dusack questioned"),
    1408: (430, "direction", "left to right at knee"),
    1429: (439, "syntax", "conjectural reading of final clause"),
    1455: (443, "body part", "second right arm rendered as right foot"),
    1548: (466, "figure side", "right to left in drawing"),
    1588: (473, "body part", "foot rendered as knee"),
    1591: (474, "actor", "possessive corrected"),
}


def notes(rows):
    s = json.loads((RAW / "meyer.json").read_bytes())["parse"]["text"]["*"]
    doc = html.fromstring(s)
    lookup = {
        el.get("id"): " ".join(el.text_content().split())
        for el in doc.xpath('//li[starts-with(@id,"cite_note-")]')
    }
    table = re.findall(r"<tr\b[^>]*>(.*?)</tr>", s, re.DOTALL)
    notes, public, selected = [], [], []
    for i, r in rows.items():
        if r["split"] == "test":
            continue
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", table[i - 3], re.DOTALL)
        cell = next(c for c in cells if "Garber_" in c)
        ids = re.findall(r'href="#(cite_note-[^"]+)', cell)
        for key in ids:
            notes.append({"id": i, "note": key, "text": lookup[key]})
            public.append((i, r["split"], key))
        if i in REVIEW:
            n, cat, reason = REVIEW[i]
            assert f"cite_note-{n}" in ids
            selected.append((i, r["split"], n, cat, reason))
    assert len(selected) == len(REVIEW)
    save("notes.csv", "id split note", public)
    save("interpretations.csv", "id split note category observation", selected)
    (LOCAL / "notes.jsonl").write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in notes)
    )
    print(
        "Note links", len(public), "rows", Counter(rows[k]["split"] for k in {p[0] for p in public})
    )


def lund(rows):
    data = json.loads((RAW / "lund.json").read_bytes())["parse"]
    assert data["revid"] == 164492
    doc = html.fromstring(data["text"]["*"])
    index = {compact(r["de"]): i for i, r in rows.items() if r["split"] == "train"}
    links = []
    for j, tr in enumerate(doc.xpath("//tr[td]"), 1):
        a, b = tr.xpath("./td")[-2:]

        def txt(cell):
            return plain(html.tostring(cell, encoding="unicode"))

        def refs(cell):
            return " ".join(cell.xpath('.//a[contains(@href,"Page:")]/text()'))

        i = index.get(compact(txt(b)))
        if i and refs(a) and refs(b):
            links.append(
                {
                    "id": i,
                    "table_row": j,
                    "print_locator": refs(b),
                    "lund_locator": refs(a),
                    "lund_de": txt(a),
                }
            )
    assert any(x["id"] == 1159 and "26r.3" in x["lund_locator"] for x in links)
    (LOCAL / "lund.jsonl").write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in links)
    )
    save(
        "lund.csv",
        "id table_row print_locator lund_locator",
        [(x["id"], x["table_row"], x["print_locator"], x["lund_locator"]) for x in links],
    )
    print("Lund aligned table candidates", len(links), "unique IDs", len({x["id"] for x in links}))


def near(tokens, groups, width=20, block=5):
    """Report best cross-split Hamming window at <=3 substitutions.

    One of four consecutive disjoint blocks must match. Index all starts on
    earlier rows and scan only offsets 0,5,10,15 in each candidate window.
    """
    assert width == 4 * block
    index = defaultdict(list)
    best = {}
    for i, a in tokens.items():
        for p in range(len(a) - width + 1):
            for d in range(0, width, block):
                for j, q in index.get(tuple(a[p + d : p + d + block]), ()):
                    b = tokens[j]
                    if groups[i] == groups[j] or q < d or q - d + width > len(b):
                        continue
                    errors = 0
                    for k in range(width):
                        errors += a[p + k] != b[q - d + k]
                        if errors > 3:
                            break
                    if errors <= 3:
                        best[j, i] = min(best.get((j, i), (4,)), (errors, q - d, p))
        for p in range(len(a) - block + 1):
            index[tuple(a[p : p + block])].append((i, p))
    return best
