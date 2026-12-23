"""Use direct cells of the parsed table tree to find data outside the course split."""

import json
import re
from collections import Counter

from lxml import html

from corpus import LOCAL, RAW, plain, save


def extra(rows):
    s = json.loads((RAW / "meyer.json").read_bytes())["parse"]["text"]["*"]
    # Preserve the frozen regex match offset only where a row starts outside nested markup.
    starts = {
        m.start(): i for i, m in enumerate(re.finditer(r"<tr\b[^>]*>.*?</tr>", s, re.DOTALL), 3)
    }
    s = re.sub(r"<tr\b", lambda m: '<tr data-row="' + str(starts.get(m.start(), 0)) + '"', s)
    doc = html.fromstring(s)

    def render(cell):
        return html.tostring(cell, encoding="unicode", with_tail=False)

    seen, other = set(), []
    for tr in doc.xpath("//tr[td]"):
        de = tr.xpath('./td[.//a[contains(@href,"_1570.pdf/")]]')
        if not de:
            continue
        assert len(de) == 1
        i = int(tr.get("data-row"))
        assert i and i not in seen
        seen.add(i)
        if i in rows:
            ens = tr.xpath('./td[.//a[contains(@href,"Garber_")]]')
            assert len(ens) == 1
            assert plain(render(de[0])) == rows[i]["de"], i
            if rows[i]["split"] != "test":
                assert plain(render(ens[0])) == rows[i]["en"], i
            continue
        cells = tr.xpath("./td")
        table = tr.xpath("ancestor::table[1]")[0]
        credit = " ".join(" ".join(table.xpath("./tbody/tr/th//text()")).split())
        a = plain(render(de[0]))
        b = "" if "No Translation" in credit else plain(render(de[0].getprevious()))
        category = "short" if i in (858, 1206, 1497) else "outside"
        if tr.xpath("./td//table") and tr.xpath('./td//a[contains(@href,"Garber_")]'):
            category = "nested"
            # Drop the internal line number column, keeping verse and headings.
            for t in cells[1].xpath('.//table[@class="zettel"]//tr/td[1]'):
                t.drop_tree()
            b = plain(render(cells[1]))
        section = tr.xpath("string(preceding::h4[1])").strip()
        pages = " ".join(dict.fromkeys(re.findall(r"_1570.pdf/(\d+)", render(de[0]))))
        other.append(
            {
                "id": i,
                "category": category,
                "section": section,
                "pages": pages,
                "credit": credit,
                "de": a,
                "en": b,
            }
        )
    assert seen.issuperset(rows)
    assert {x["id"] for x in other if x["category"] == "nested"} == {1108, 1208}
    (LOCAL / "supplement.jsonl").write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in other)
    )
    save(
        "supplement.csv",
        "id category section pages de_words en_words credit",
        (
            (
                x["id"],
                x["category"],
                x["section"],
                x["pages"],
                len(x["de"].split()),
                len(x["en"].split()),
                x["credit"],
            )
            for x in other
        ),
    )
    print(
        "Outside frozen inventory",
        Counter((x["category"], x["section"], bool(x["en"])) for x in other),
    )
    return other


if __name__ == "__main__":
    from corpus import extract

    extra({r["id"]: r for r in extract()})
