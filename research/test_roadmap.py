"""Offline browser checks for the research roadmap and its ledger integration."""
import importlib.util
import json
from pathlib import Path
import unittest

DOCS = Path(__file__).resolve().parents[1] / "docs"


@unittest.skipUnless(importlib.util.find_spec("playwright"), "requires Playwright and Chromium")
class Roadmap(unittest.TestCase):
    def test_map(self):
        from playwright.sync_api import sync_playwright

        tasks = json.loads((DOCS / 'tasks.json').read_text())
        extra = dict(id='X-NEW', area='Other', phase=2, title='New proposal',
                     deliverable='Run a pilot', after=['F1'])
        state = dict(schema=1, work={}, extra=[extra])
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for width in (1280, 380):
                page = browser.new_page(viewport=dict(width=width, height=900))
                page.route('https://local.test/**', lambda route: route.fulfill(
                    path=DOCS / (route.request.url.split('/')[-1] or 'index.html')))
                page.route('https://api.github.com/**', lambda route: route.abort())
                page.route('https://raw.githubusercontent.com/**', lambda route: route.fulfill(
                    json=state, headers={'Access-Control-Allow-Origin': '*'}))
                page.goto('https://local.test/')
                page.wait_for_selector('.branch')
                page.click('#mapExpand')
                self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
                for phase in ('', '1', '2'):
                    page.select_option('#mapPhase', phase)
                    links = page.locator('.twig a').evaluate_all('a=>a.map(x=>x.hash)')
                    expected = ['#task-' + t['id'] for t in tasks + [extra]
                                if not phase or str(t['phase']) == phase]
                    self.assertCountEqual(links, expected)
                page.locator('#direction-5').evaluate('d=>d.open=true')
                page.click('.twig a[href="#task-X-NEW"]')
                page.wait_for_selector('#task-X-NEW[open] .waiting')
                page.click('#task-X-NEW a[href="#task-F1"]')
                page.wait_for_selector('#task-F1[open]')
                page.close()
            browser.close()
