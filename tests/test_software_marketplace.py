"""Public software links keep customer authentication on the marketplace."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
import unittest


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.scripts = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "a":
            self.links.add(fields.get("href"))
        if tag == "script":
            self.scripts.add(fields.get("src"))


class MarketplaceLinks(unittest.TestCase):
    def test_customer_links_in_built_pages(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory) / "site"
            subprocess.run(["zola", "build", "--output-dir", str(site)], cwd=root,
                           capture_output=True, check=True)
            market = "https://terraphim-skills.md/software/"
            for page, target in (
                ("terraphim-llm-proxy", "terraphim-proxy/"),
                ("terraphim-llm-proxy/download", "terraphim-proxy/#downloads"),
                ("posts/role-workshops", "terraphim-desktop/"),
            ):
                with self.subTest(page=page):
                    links = Links()
                    links.feed((site / page / "index.html").read_text())
                    self.assertIn(market + target, links.links)
                    self.assertTrue(links.scripts.isdisjoint(
                        {"/js/proxy-helpers.js", "/js/proxy-buy.js", "/js/proxy-download.js"}))
