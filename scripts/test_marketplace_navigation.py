"""Marketplace navigation must be consistent on every built page.

The test builds the real site with Zola and reads the generated HTML. It does
not contact the Marketplace, so it says nothing about whether a page is live.
"""
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parent.parent
MARKET = "https://terraphim-skills.md/"
DEEP_LINKS = [
    ("Marketplace home", MARKET),
    ("Skills", MARKET + "skills/"),
    ("Terraphim Desktop", MARKET + "software/terraphim-desktop/"),
    ("Terraphim Proxy", MARKET + "software/terraphim-proxy/"),
    ("Books", MARKET + "books/"),
    ("Context Engineering", MARKET + "books/context-engineering/"),
    ("Mind Management in the Age of AI", MARKET + "books/mind-management-ai/"),
]
REGIONS = ("topbar-nav", "nav-mobile-menu", "footer-marketplace", "prose", "section-subtitle")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    """Collect (label, href) pairs separately for each named page region."""

    def __init__(self, html):
        super().__init__()
        self.stack = []
        self.regions = {}
        self.link = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        fields = dict(attrs)
        classes = (fields.get("class") or "").split()
        region = next((name for name in REGIONS if name in classes), None)
        if region:
            self.regions.setdefault(region, [])
        self.stack.append((tag, region))
        if tag == "a":
            self.link = [fields.get("href"), ""]

    def handle_data(self, data):
        if self.link:
            self.link[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.link:
            href, text = self.link
            for name in {region for _, region in self.stack if region}:
                self.regions[name].append((" ".join(text.split()), href))
            self.link = None
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break


class MarketplaceNavigationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.site = Path(temp.name) / "site"
        build = subprocess.run(["zola", "build", "--output-dir", str(cls.site)],
                               cwd=REPO, capture_output=True, text=True)
        if build.returncode:
            raise AssertionError(f"zola build failed:\n{build.stderr[-4000:]}")

    def page(self, path):
        return Page((self.site / path / "index.html").read_text(encoding="utf-8"))

    def hrefs(self, path, region="prose"):
        return {href for _, href in self.page(path).regions[region]}

    def test_every_themed_page_has_the_same_marketplace_navigation(self):
        checked = 0
        for path in self.site.rglob("*.html"):
            html = path.read_text(encoding="utf-8", errors="ignore")
            # Redirect stubs, JSON pages and the standalone editor have no site header.
            if 'class="topbar"' not in html:
                continue
            checked += 1
            regions = Page(html).regions
            with self.subTest(page=path.relative_to(self.site).as_posix()):
                for menu in ("topbar-nav", "nav-mobile-menu"):
                    self.assertEqual(
                        [link for link in regions[menu] if link[0] == "Marketplace"],
                        [("Marketplace", MARKET)], menu)
                self.assertEqual(regions["topbar-nav"], regions["nav-mobile-menu"])
                self.assertEqual(regions["footer-marketplace"], DEEP_LINKS)
        self.assertGreater(checked, 50, "too few themed pages were built")

    def test_key_page_types_are_themed(self):
        for path in ("", "docs/installation", "docs/graph-embeddings-interactive",
                     "posts/desktop-onboarding", "terraphim-llm-proxy", "tags"):
            with self.subTest(page=path or "home"):
                self.assertIn("footer-marketplace", self.page(path).regions)
        not_found = Page((self.site / "404.html").read_text(encoding="utf-8"))
        self.assertEqual(not_found.regions["footer-marketplace"], DEEP_LINKS)

    def test_book_page_keeps_kindle_links_beside_the_marketplace(self):
        links = self.hrefs("posts/context-engineering-book-announcement")
        self.assertLessEqual({
            "https://www.amazon.com/dp/B0HMZBWH5Q",
            "https://www.amazon.co.uk/dp/B0HMZBWH5Q",
            MARKET + "books/",
            MARKET + "books/context-engineering/",
        }, links)

    def test_homepage_leads_to_book_announcement_and_direct_edition(self):
        post = "posts/mind-management-ai"
        self.assertIn("https://terraphim.ai/" + post + "/", self.hrefs("", "section-subtitle"))
        self.assertIn(MARKET + "books/mind-management-ai/", self.hrefs(post))

    def test_onboarding_stays_public_and_links_to_desktop(self):
        links = self.hrefs("posts/desktop-onboarding")
        self.assertIn(MARKET + "software/terraphim-desktop/", links)
        for name in ("Onboarding.zip", "Onboarding.md", "Onboarding.mp4",
                     "Onboarding.vtt", "Transcript.md"):
            with self.subTest(file=name):
                public = f"/demos/desktop-onboarding/{name}"
                self.assertIn(public, links)
                self.assertTrue((self.site / public.lstrip("/")).is_file())

    def test_proxy_download_link_keeps_its_anchor(self):
        self.assertIn(MARKET + "software/terraphim-proxy/#downloads",
                      self.hrefs("terraphim-llm-proxy/download"))

    def test_marketplace_book_links_make_no_availability_claim(self):
        claim = re.compile(r"\b(buy|purchase|order|download|available|out now)\b", re.I)
        for path in ("", "posts/context-engineering-book-announcement"):
            for links in self.page(path).regions.values():
                for label, href in links:
                    if href and href.startswith(MARKET + "books/"):
                        with self.subTest(page=path or "home", label=label):
                            self.assertNotRegex(label, claim)

    def test_redirects_from_both_forges_are_published(self):
        rules = [line.split() for line in
                 (self.site / "_redirects").read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.startswith("#")]
        self.assertIn(["/posts/skill-spotlight-terraphim-grep/",
                       MARKET + "skills/terraphim-grep/", "302"], rules)
        target = "/posts/teaching-ai-agents-to-learn-from-mistakes"
        self.assertIn(["/posts/teaching-ai-agents-to-learn-from-their-mistakes",
                       target, "301"], rules)
        self.assertTrue((self.site / target.lstrip("/") / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()
