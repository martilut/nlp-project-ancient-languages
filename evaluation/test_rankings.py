"""Regression checks for the CLI and the rendered Pages leaderboard."""
import importlib.util
from urllib.parse import urlparse
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Rankings(unittest.TestCase):
    def test_primary_cli(self):
        result = subprocess.check_output(
            [sys.executable, "-m", "evaluation.leaderboard"], cwd=ROOT, text=True
        )
        self.assertIn("QDUEL-03 chrF 64.02391333736915 reported", result)
        self.assertIn("B2-AngrySigma-20261223-01-glm chrF 52.09", result)
        self.assertNotIn("-glm-retry", result)

    @unittest.skipUnless(importlib.util.find_spec("playwright"), "requires Playwright and Chromium")
    def test_pages(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.route("https://local.test/**", lambda route: route.fulfill(
                path=ROOT / "docs" / (urlparse(route.request.url).path.split("/")[-1] or "index.html")
            ))
            def remote(route):
                name = Path(urlparse(route.request.url).path).name
                if name == 'board.json':
                    route.fulfill(json={"schema": 1, "extra": [], "work": {}})
                elif remote.online:
                    route.fulfill(path=ROOT / 'docs' / name)
                else:
                    route.abort()
            remote.online = False
            page.route("https://raw.githubusercontent.com/**", remote)
            page.route("https://api.github.com/**", lambda route: route.fulfill(json=[]))
            page.goto("https://local.test/")
            page.wait_for_selector("#registry tr")
            primary = page.locator("#metrics").inner_text()
            registry = page.locator("#registry").inner_text()
            for arm in ("A", "B"):
                self.assertIn("B3-AngrySigma-20261225-01-" + arm, primary)
            self.assertIn("52.09", primary)
            self.assertNotIn("selective retries", primary)
            self.assertIn("glm-retry", registry)
            self.assertIn("secondary", registry)
            self.assertIn("7 reconstructed", registry)
            qduel = page.locator('#metrics tr').filter(has_text='QDUEL-03 · glossary + retrieval')
            self.assertIn("64.02", qduel.inner_text())
            self.assertIn("reported", qduel.inner_text())
            self.assertIn("62.85", qduel.inner_text())
            self.assertIn("38.04", qduel.inner_text())
            self.assertIn("QDUEL-03 · matched control", primary)
            self.assertTrue(qduel.locator('a').get_attribute('href').endswith('/research/runs/QDUEL-03/report.md'))
            self.assertIn("57.73", primary)
            self.assertIn("47.92", primary)
            self.assertIn("matched control", primary)
            self.assertNotIn("attempt1", primary)
            self.assertIn("attempt1", registry)
            self.assertIn("Deployed snapshot", page.inner_text("#dataHealth"))
            remote.online = True
            page.click("#refresh")
            page.wait_for_function("document.getElementById('dataHealth').textContent.includes('main')")
            self.assertEqual(primary, page.inner_text("#metrics"))
            self.assertEqual(registry, page.inner_text("#registry"))
            browser.close()
