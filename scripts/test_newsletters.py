"""Exercise the Terraphim newsletter choices on rendered Zola pages."""

from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
import unittest


class NewsletterLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.in_newsletter = False

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "aside" and fields.get("aria-labelledby") == "newsletter-title":
            self.in_newsletter = True
        if tag == "a" and self.in_newsletter:
            self.links.append(fields["href"])

    def handle_endtag(self, tag):
        if tag == "aside":
            self.in_newsletter = False


class NewsletterTest(unittest.TestCase):
    def test_public_subscription_choices(self):
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp) / "site"
            subprocess.run(["zola", "build", "--output-dir", str(site)],
                           cwd=Path(__file__).resolve().parents[1], check=True)
            for path in ("", "how-tos", "how-tos/synonym-search"):
                with self.subTest(path=path):
                    html = (site / path / "index.html").read_text()
                    parser = NewsletterLinks()
                    parser.feed(html)
                    self.assertEqual(parser.links, [
                        "https://terraphim.substack.com/subscribe",
                        "https://terraphim.beehiiv.com/subscribe",
                    ])
                    self.assertEqual(html.count('id="newsletter-title"'), 1)
                    self.assertNotIn("alexmikhalev.substack.com", html)
                    self.assertNotIn("metacortexengineer.beehiiv.com", html)
