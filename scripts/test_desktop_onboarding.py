"""Check the actual public workbook and the files a learner extracts."""
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

MEDIA = Path(__file__).resolve().parents[1] / "static/demos/desktop-onboarding"


class DesktopOnboardingTests(unittest.TestCase):
    def test_kit_matches_standalone_downloads(self):
        files = ["Onboarding.md", "Onboarding.mp4", "Onboarding.vtt", "Transcript.md"]
        with ZipFile(MEDIA / "Onboarding.zip") as kit:
            self.assertCountEqual(kit.namelist(), files)
            for name in files:
                self.assertEqual(kit.read(name), (MEDIA / name).read_bytes(), name)

    def test_workbook_avoids_identifier_escaping_and_has_two_reports(self):
        workbook = (MEDIA / "Onboarding.md").read_text(encoding="utf-8")
        # NSH 0.6.1 escapes bare intraword underscores on export. Even one
        # changed line elsewhere can prevent a checkbox edit from saving.
        prose = re.sub(r"```.*?```|`[^`\n]*`", "", workbook, flags=re.S)
        self.assertNotRegex(prose, r"\w_\w")
        self.assertIn("`GITEA_URL`", workbook)
        self.assertIn("- [ ] Check the release with Sam.", workbook)
        self.assertEqual(workbook.count("LIME-42"), 2)
        for platform in ("Mac", "Omarchy"):
            self.assertIn(f"LIME-42 · {platform} report.", workbook)
