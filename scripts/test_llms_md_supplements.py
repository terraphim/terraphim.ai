"""The shipped wrapper indexes the supplementary Laya documents on the real site."""

from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SUPPLEMENTS = [f"data/laya-vs-terraphim-grep/{name}" for name in (
    "PUBLICATION-CHANGES.md", "experiment/README.md", "experiment/protocol.md", "results.md")]


class SupplementaryMarkdownTest(unittest.TestCase):
    def test_listed_unchanged_and_other_markdown_still_fails(self):
        # The pull-request gate and the deploy use different base URLs.
        for base in ("http://127.0.0.1:8879", "https://terraphim.ai"):
            with self.subTest(base=base), tempfile.TemporaryDirectory() as temp:
                site = Path(temp) / "site"
                subprocess.run(["zola", "build", "--base-url", base, "--output-dir", str(site)],
                               cwd=ROOT, check=True, capture_output=True)

                def publish():
                    return subprocess.run(["bash", "scripts/llms-md.sh", str(site), base],
                                          cwd=ROOT, capture_output=True, text=True)

                result = publish()
                self.assertEqual(result.returncode, 0, result.stderr)
                llms = (site / "llms.txt").read_text(encoding="utf-8")
                for rel in SUPPLEMENTS:
                    self.assertEqual(llms.count(f"]({base}/{rel})"), 1, rel)
                    self.assertEqual((site / rel).read_bytes(), (ROOT / "static" / rel).read_bytes(), rel)

                stray = "data/laya-vs-terraphim-grep/unlisted.md"
                (site / stray).write_text("# Unlisted\n", encoding="utf-8")
                result = publish()
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr.splitlines(),
                                 [f"llms-md: {stray}: Markdown file is not linked in llms.txt"])


if __name__ == "__main__":
    unittest.main()
