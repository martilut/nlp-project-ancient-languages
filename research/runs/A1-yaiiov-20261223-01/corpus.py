"""Reproduce the course extraction and compare German cells to their cited sections."""

import csv
import hashlib
import html
import json
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher

from fetch import DATA, RAW, ROOT, page_revisions

OUT = ROOT / "results"
LOCAL = ROOT / "private"
LABEL = r'<small style="font-weight:normal; vertical-align:text-bottom;">.*?</small>'
DIGEST = "dea5d69f6b25225ffec78a90a49a9c53a699c659567535c0327b8f78d9fffeec"


def save(name, cols, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols.split())
        w.writerows(rows)


def plain(s):
    # Match the inventory's rendering, including its treatment of line breaks.
    s = re.sub(LABEL, "", s, flags=re.DOTALL)
    s = re.sub(r"<sup\b[^>]*>.*?</sup>", "", s, flags=re.DOTALL)
    s = re.sub(r"</p>|<br[^>]*>", " ", s)
    return " ".join(html.unescape(re.sub("<[^>]*>", "", s)).split())


def sources():
    book, revisions = {}, {}
    for f in RAW.glob("sections-*.json"):
        for page in json.loads(f.read_bytes())["query"]["pages"]:
            num = int(page["title"].split("/")[-1])
            rev = page["revisions"][0]
            revisions[num] = rev["revid"]
            s = rev["slots"]["main"]["content"]
            s = re.sub(r"<noinclude>.*?</noinclude>|<ref\b.*?</ref>", "", s, flags=re.DOTALL)
            for _ in range(2):
                s = re.sub(r"\{\{dec\|[us]\|([^{}]+)}}", r"\1", s)
            s = re.sub(r"\{\{red\|(?:b=1\|)?([^}]+)}}", r"\1", s)
            book[num, "whole"] = plain(s)
            for k, body in re.findall(
                r'<section begin="(\d+)"\s*/>(.*?)<section end="\1"\s*/>', s, re.DOTALL
            ):
                book[num, k] = plain(body)
    assert revisions == page_revisions(), "Page revisions changed"
    return book


def compact(s):
    return "".join(c for c in unicodedata.normalize("NFC", s).casefold() if c.isalnum())


def compare(book, page, label, fragment):
    if page == 0:
        return "unlabelled", "", ""
    match = re.search(r"\.(\d+)$", label)
    key = match[1] if match else "whole"
    a = compact(fragment)
    b = compact(book.get((page, key), ""))
    if a == b and a:
        return "match", 1, ""
    whole = compact(book[page, "whole"])
    if a and a in whole:
        other = [k for pg, k in book if pg == page and k != "whole" and a == compact(book[pg, k])]
        kind = "other_section" if other else "on_page"
    else:
        other, kind = [], "inspect"
    return (
        kind,
        round(SequenceMatcher(None, a, b, autojunk=False).ratio(), 4),
        " ".join(map(str, other)),
    )


def extract():
    OUT.mkdir(exist_ok=True)
    for name, digest in [
        ("meyer-splits.csv", "69a6f074fc22ba01a0cfb7a7a254646724629ccd96f9cfdce0cb82b24d8e64c3"),
        (
            "meyer-candidates.csv",
            "117976820e2a86d49f3ff702870fa6eeb37003d70c298607753494f0802a13a7",
        ),
    ]:
        assert hashlib.sha256((DATA / name).read_bytes()).hexdigest() == digest
    manifest = {
        int(m["id"]): m
        for m in csv.DictReader((DATA / "meyer-splits.csv").read_text().splitlines())
    }
    cand = {
        int(m["html_row"]): m
        for m in csv.DictReader((DATA / "meyer-candidates.csv").read_text().splitlines())
    }
    data = json.loads((RAW / "meyer.json").read_bytes())["parse"]
    assert data["revid"] == 168318
    pairs, refs, small = [], [], []
    for pos, row in enumerate(
        re.findall(r"<tr\b[^>]*>(.*?)</tr>", data["text"]["*"], re.DOTALL), 1
    ):
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.DOTALL)
        de = [c for c in cells if "_1570.pdf/" in c]
        en = [c for c in cells if "Garber_" in c]
        if len(de) != 1 or len(en) != 1 or de == en:
            continue
        d, e = de[0], en[0]
        ch = re.search(r"Garber_([A-Za-z0-9_%]+?)_2023", e)
        pages = " ".join(dict.fromkeys(re.findall(r"_1570.pdf/(\d+)", d)))
        if not (ch and pages):
            continue
        # The API fragment omits two rows from the full HTML at this revision.
        i = pos + 2
        a, b = plain(d), plain(e)
        letters = [sum(map(str.isalpha, t)) for t in (a, b)]
        if min(letters) < 50:
            small.append((i, ch[1], pages, *letters))
            continue
        m = manifest[i]
        assert [ch[1], pages, str(len(a.split())), str(len(b.split()))] == [
            m[k] for k in ("chapter", "pages", "de_words", "en_words")
        ]
        assert letters == [int(cand[i][k]) for k in ("de_letters", "en_letters")]
        marks = list(re.finditer(LABEL, d, re.DOTALL))
        fragments = []
        for j, mark in enumerate(marks):
            link = re.search(r'_1570.pdf/(\d+)">(.*?)</a>', mark[0])
            assert link
            end = marks[j + 1].start() if j + 1 < len(marks) else len(d)
            fragments.append((int(link[1]), plain(link[2]), plain(d[mark.end() : end])))
        prefix = plain(d[: marks[0].start()])
        assert compact(prefix + " ".join(t[-1] for t in fragments)) == compact(a)
        if prefix:
            assert m["split"] == "excluded"
            fragments.insert(0, (0, "unlabelled", prefix))
        refs.append((a, b))
        rec = {
            "id": i,
            "chapter": ch[1],
            "pages": pages,
            "split": m["split"],
            "de": a,
            "fragments": fragments,
            "verse": bool(re.search("<br", d)),
            "en_labels": re.findall(r'Garber_[^"]+">(.*?)</a>', e),
        }
        if m["split"] != "test":
            rec["en"] = b
        pairs.append(rec)
    assert hashlib.sha256(repr(refs).encode()).hexdigest() == DIGEST
    assert [r["id"] for r in pairs] == list(manifest) == list(cand)
    assert Counter(r["split"] for r in pairs) == {
        "train": 484,
        "dev": 98,
        "test": 118,
        "excluded": 42,
    }
    save("short.csv", "id chapter pages de_letters en_letters", small)
    book = sources()
    checks = [
        (r["id"], r["split"], p, label, *compare(book, p, label, frag))
        for r in pairs
        for p, label, frag in r["fragments"]
    ]
    save("sections.csv", "id split page locator status similarity matched_section", checks)
    print(
        "Verified",
        len(pairs),
        "candidates;",
        len(small),
        "short rows;",
        Counter(t[4] for t in checks),
    )
    for group in ("train", "dev", "test", "excluded"):
        with (LOCAL / f"meyer-{group}.jsonl").open("w", encoding="utf-8") as f:
            for r in pairs:
                if r["split"] == group:
                    print(json.dumps(r, ensure_ascii=False), file=f)
    return pairs


if __name__ == "__main__":
    extract()
