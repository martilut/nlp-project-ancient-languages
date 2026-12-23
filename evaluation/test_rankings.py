"""Regression checks for the CLI and the rendered Pages leaderboard."""
import importlib.util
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
        self.assertIn("B2-AngrySigma-20261223-01-glm chrF 52.09", result)
        self.assertNotIn("-glm-retry", result)

    @unittest.skipUnless(importlib.util.find_spec("playwright"), "requires Playwright and Chromium")
    def test_pages(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.route("https://local.test/**", lambda route: route.fulfill(
                path=ROOT / "docs" / (route.request.url.split("/")[-1] or "index.html")
            ))
            page.route("https://raw.githubusercontent.com/**", lambda route: route.fulfill(
                json={"schema": 1, "extra": [], "work": {}},
                headers={"Access-Control-Allow-Origin": "*"},
            ))
            page.goto("https://local.test/")
            page.wait_for_selector("#registry tr")
            primary = page.locator("#metrics").inner_text()
            registry = page.locator("#registry").inner_text()
            self.assertIn("52.09", primary)
            self.assertNotIn("selective retries", primary)
            self.assertIn("glm-retry", registry)
            self.assertIn("secondary", registry)
            self.assertIn("7 reconstructed", registry)
            browser.close()
