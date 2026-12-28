"""Run against the private offline packet in a clean browser."""

import json
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    b = pw.chromium.launch()
    for width in [1280, 390]:
        ctx = b.new_context(offline=True, viewport=dict(width=width, height=800))
        p = ctx.new_page()
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.set_default_timeout(2500)
        p.goto(Path(sys.argv[1]).resolve().as_uri())
        assert not errors, errors
        for i, n in enumerate([27, 28, 20, 20, 12]):
            p.locator("#tabs button").nth(i).click()
            assert p.locator("#jump option").count() == n, (
                i,
                p.locator("#jump option").count(),
            )
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        p.locator("#tabs button").first.click()
        for f in p.locator("#fields select").all():
            f.select_option(index=1)
        for f in p.locator("textarea").all():
            f.fill("example")
        p.click("#complete")
        p.click("#next")
        p.click("#prev")
        with p.expect_download() as save:
            p.click("#save")
        path = Path(tmp) / "data.json"
        save.value.save_as(path)
        d = json.loads(path.read_text())
        assert set(d) == {"packet", "answers"} and d["answers"]["0"]["done"]
        p.evaluate("localStorage.clear()")
        p.reload()
        p.set_input_files("#file", path)
        p.wait_for_function(
            "document.querySelector('#jump option').textContent.startsWith('✓')"
        )
        assert not errors, errors
        ctx.close()
        print(width, "passed")
    b.close()
