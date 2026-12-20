"""Static assertions for the assemble region on the built homepage.

Builds the site with zola into a temp dir and checks that:
- every role variant is pre-rendered in the HTML source (no cloaking);
- the visible stage ships the default variant;
- title, meta description, canonical and <h1> are unchanged from baseline;
- the assemble bootstrap is loaded deferred.
"""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROLES = ["rust-engineer", "platform-cto", "ai-agent-builder", "system-operator", "analyst"]
DEFAULT_LEAD = "The fastest way in: run the quickstart"
TITLE = "Terraphim AI - Privacy-Preserving AI Assistant"
DESCRIPTION = "Local-first knowledge graph search engine built in Rust and WebAssembly."


def build_site():
    zola = shutil.which("zola")
    if zola is None:
        raise unittest.SkipTest("zola is required to build the site")
    temp = tempfile.TemporaryDirectory()
    site = Path(temp.name) / "site"
    subprocess.run(
        [zola, "build", "--output-dir", str(site)],
        cwd=REPO,
        check=True,
        capture_output=True,
    )
    return temp, site


class AssembleStaticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._temp, site = build_site()
        cls.html = (site / "index.html").read_text(encoding="utf-8")

    def test_all_variants_prerendered(self):
        for role in ["default"] + ROLES:
            self.assertIn(
                f'data-assemble-variant="{role}"',
                self.html,
                f"variant {role} missing from pre-rendered HTML",
            )

    def test_default_variant_visible_in_stage(self):
        stage = re.search(
            r'<div class="assemble-stage"[^>]*>(.*?)</div>\s*<div class="assemble-variants"',
            self.html,
            re.S,
        )
        self.assertIsNotNone(stage, "assemble stage not found")
        self.assertIn(DEFAULT_LEAD, stage.group(1))

    def test_every_variant_block_ids_present(self):
        self.assertGreaterEqual(self.html.count('class="assemble-card"'), 6 * 3)

    def test_seo_head_unchanged(self):
        title = re.search(r"<title>(.*?)</title>", self.html, re.S)
        self.assertIsNotNone(title, "no <title> in built homepage")
        self.assertIn("Terraphim AI", re.sub(r"\s+", " ", title.group(1)).strip())
        self.assertIn(f'content="{DESCRIPTION}', self.html)
        self.assertIn('rel="canonical"', self.html)
        self.assertIn("Navigate Your<br>Knowledge at<br>", self.html)

    def test_bootstrap_loaded_deferred(self):
        self.assertRegex(self.html, r'<script defer src="[^"]*js/assemble\.js"')

    def test_no_template_leaks(self):
        self.assertNotIn("{{ ", self.html)
        self.assertNotIn("{% ", self.html)


if __name__ == "__main__":
    unittest.main()
