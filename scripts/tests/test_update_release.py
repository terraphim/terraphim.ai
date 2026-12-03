#!/usr/bin/env python3
"""Regression tests for scripts/update_release.py using real filesystem
inputs captured from actual source revisions and recorded release/channel
JSON. No mocked services."""
import http.server
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import update_release as u  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures" / "release-update"


def tree(name: str, dest: Path) -> Path:
    src = FIX / "source" / name
    target = dest / name
    shutil.copytree(src, target)
    return target


def snapshot(name: str) -> u.ReleaseSnapshot:
    return u.load_snapshot(FIX / "snapshot" / name)


class AdmissionTests(unittest.TestCase):
    def test_complete_snapshot_admits_all_seven(self):
        snap = snapshot("complete.json")
        self.assertEqual(
            set(snap.components),
            {"core", "clients", "editor", "vscode", "cursor", "zed", "continue"})
        self.assertEqual(str(snap.components["clients"].version), "1.21.22")
        self.assertEqual(str(snap.components["core"].version), "1.21.3")
        # prefixed selectors resolve their own series inside terraphim-ai
        self.assertEqual(snap.components["vscode"].tag, "terraphim_vscode-v0.1.7")
        self.assertEqual(snap.components["continue"].tag, "terraphim_continue-v0.1.1")
        # core selector excludes prefixed tags in the same repository
        self.assertEqual(snap.components["core"].tag, "v1.21.3")

    def test_core_pinned_to_1x_series(self):
        # the fixture's terraphim-ai list includes the date-versioned
        # v2026.05.30 release; the 1.x product series must still win
        snap = snapshot("complete.json")
        self.assertEqual(snap.components["core"].tag, "v1.21.3")
        self.assertEqual(str(snap.components["core"].version), "1.21.3")

    def test_incomplete_channels_skip_clients_only(self):
        snap = snapshot("incomplete-channels.json")
        self.assertNotIn("clients", snap.components)
        self.assertIn("cursor", snap.components)
        self.assertIn("core", snap.components)

    def test_downgrade_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = tree("terraphim.ai", Path(d))
            with self.assertRaises(u.RejectedInput):
                u.plan_updates(root, u.TargetRepository.WEBSITE,
                               snapshot("downgrade.json"))

    def _snapshot_with(self, mutate) -> u.ReleaseSnapshot:
        body = json.loads((FIX / "snapshot" / "complete.json").read_text())
        mutate(body)
        fd = tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False)
        with fd:
            json.dump(body, fd)
        self.addCleanup(Path(fd.name).unlink)
        return u.load_snapshot(Path(fd.name))

    def test_windows_target_rejected(self):
        def add_windows(body):
            body["channels"]["terraphim-agent"]["assets"][
                "x86_64-pc-windows-msvc"] = {
                "path": "terraphim-agent/x.zip",
                "sha256": "0" * 64, "size": 1}
        snap = self._snapshot_with(add_windows)
        self.assertNotIn("clients", snap.components)
        self.assertIn("Windows", snap.skipped["clients"])
        # unrelated components still admit
        self.assertIn("core", snap.components)

    def test_missing_published_at_unadmitted(self):
        def blank_date(body):
            for r in body["repositories"]["terraphim/terraphim-ai"]:
                if r["tag_name"] == "v1.21.3":
                    r["published_at"] = ""
        snap = self._snapshot_with(blank_date)
        self.assertNotIn("core", snap.components)

    def test_untrusted_release_url_unadmitted(self):
        def evil_url(body):
            for r in body["repositories"]["terraphim/terraphim-ai"]:
                if r["tag_name"] == "v1.21.3":
                    r["html_url"] = "javascript:alert(1) | x | [y](z)"
        snap = self._snapshot_with(evil_url)
        self.assertNotIn("core", snap.components)


class WebsiteFieldTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = tree("terraphim.ai", Path(self.tmp.name))
        self.snap = snapshot("complete.json")

    def read(self, rel):
        return (self.root / rel).read_text()

    def test_no_drift_on_current_source(self):
        # fixture source already displays the admitted versions
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        changed = [f.path for f in plan.files
                   if f.original_sha256 != f.proposed_sha256]
        # README migrates (markers inserted); all other fields already current
        self.assertEqual(changed, ["README.md"])

    def test_stale_fields_repaired_and_history_preserved(self):
        # deliberately stale the active fields back to 1.21.20/9 October
        for rel in ("config.toml", "content/releases.md",
                    "content/docs/installation.md",
                    "themes/WarpDrive/templates/index.html",
                    "themes/WarpDrive/static/js/site.js"):
            p = self.root / rel
            p.write_text(p.read_text().replace("1.21.22", "1.21.20"))
        releases = self.root / "content/releases.md"
        releases.write_text(
            releases.read_text().replace("15 October 2026", "9 October 2026", 1))
        history_before = releases.read_text().split("## Previous Release")[1]

        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        receipt = u.apply_plan(plan, self.root)

        self.assertIn('release_version = "1.21.22"', self.read("config.toml"))
        self.assertIn('version = "1.21.16"', self.read("config.toml"))  # dev version kept
        self.assertIn("## Latest Release: v1.21.22", self.read("content/releases.md"))
        self.assertIn("**Released:** 15 October 2026", self.read("content/releases.md"))
        self.assertIn("**Latest Stable:** v1.21.22", self.read("content/releases.md"))
        self.assertIn("terraphim-agent-1.21.22-", self.read("content/releases.md"))
        self.assertIn("v1.21.22 ships across", self.read("content/releases.md"))
        # pre-1.21.15 inside the active block must not be rewritten
        self.assertIn("pre-1.21.15", self.read("content/releases.md"))
        # historical block byte-identical
        self.assertEqual(
            self.read("content/releases.md").split("## Previous Release")[1],
            history_before)
        # installation.md slots
        self.assertIn("--version 1.21.22", self.read("content/docs/installation.md"))
        self.assertIn("VERSION=1.21.22", self.read("content/docs/installation.md"))
        self.assertIn("terraphim-agent 1.21.22", self.read("content/docs/installation.md"))
        self.assertIn("1.85.0", self.read("content/docs/installation.md"))
        # index.html fallbacks and site.js
        self.assertIn("default(value='1.21.22')",
                      self.read("themes/WarpDrive/templates/index.html"))
        self.assertIn("|| '1.21.22'",
                      self.read("themes/WarpDrive/static/js/site.js"))
        self.assertEqual(receipt["outcome"], "applied")

    def test_idempotent_second_run(self):
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        u.apply_plan(plan, self.root)
        snapshot_bytes = {p: (self.root / p).read_bytes()
                          for p in ("config.toml", "content/releases.md",
                                    "README.md")}
        plan2 = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        u.apply_plan(plan2, self.root)
        for p, b in snapshot_bytes.items():
            self.assertEqual((self.root / p).read_bytes(), b)


class ReadmeRegionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = tree("terraphim.ai", Path(self.tmp.name))
        self.snap = snapshot("complete.json")

    def test_first_run_inserts_markers(self):
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        u.apply_plan(plan, self.root)
        text = self.readme()
        self.assertEqual(text.count(u.README_MARKER_START), 1)
        self.assertEqual(text.count(u.README_MARKER_END), 1)
        self.assertIn("| Cursor plugin | [v0.2.7]", text)
        self.assertIn("| VS Code extension | [0.1.7]", text)
        self.assertIn("| Continue integration | [0.1.1]", text)
        self.assertIn("official Zed catalogue submission remains pending", text)
        # content outside the region preserved
        self.assertIn("# Terraphim website", text)
        self.assertIn("releases/latest", text)

    def readme(self):
        return (self.root / "README.md").read_text()

    def test_marked_region_rewritten_only(self):
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        # corrupt a row inside the region; run again
        p = self.root / "README.md"
        p.write_text(p.read_text().replace("[v0.2.7]", "[v0.2.5]"))
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        self.assertIn("[v0.2.7]", self.readme())

    def test_unadmitted_row_preserved(self):
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE,
                              snapshot("incomplete-channels.json"))
        u.apply_plan(plan, self.root)
        self.assertIn("| CLI clients | [v1.21.22]", self.readme())

    def test_unexpected_marker_free_structure_rejected(self):
        p = self.root / "README.md"
        p.write_text(p.read_text().replace("## Current downloads",
                                           "## Downloads overview"))
        with self.assertRaises(u.RejectedInput):
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)

    def test_duplicate_markers_rejected(self):
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        p = self.root / "README.md"
        p.write_text(p.read_text() + "\n" + u.README_MARKER_START + "\n"
                     + u.README_MARKER_END + "\n")
        with self.assertRaises(u.RejectedInput):
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)

    def test_inverted_markers_rejected(self):
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        p = self.root / "README.md"
        # swap marker order so END precedes START
        text = p.read_text()
        i_start = text.index(u.README_MARKER_START)
        i_end = text.index(u.README_MARKER_END)
        assert i_start < i_end
        inverted = (text[:i_start] + u.README_MARKER_END
                    + text[i_start + len(u.README_MARKER_START):i_end]
                    + u.README_MARKER_START
                    + text[i_end + len(u.README_MARKER_END):])
        p.write_text(inverted)
        with self.assertRaises(u.RejectedInput):
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)


class ApplySafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = tree("terraphim.ai", Path(self.tmp.name))
        self.snap = snapshot("complete.json")

    def test_original_hash_conflict_aborts(self):
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        readme = self.root / "README.md"
        before = readme.read_bytes()
        readme.write_bytes(before + b"\nlocal edit\n")
        with self.assertRaises(u.OperationalFailure):
            u.apply_plan(plan, self.root)
        self.assertEqual(readme.read_bytes(), before + b"\nlocal edit\n")

    def test_mid_apply_failure_restores_replaced_files(self):
        # a fault on the second replace must restore the first file;
        # stale several fields first so the plan is multi-file
        for rel in ("config.toml", "content/releases.md",
                    "content/docs/installation.md"):
            p = self.root / rel
            p.write_text(p.read_text().replace("1.21.22", "1.21.20"))
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap)
        changed = [f for f in plan.files
                   if f.original_sha256 != f.proposed_sha256]
        self.assertGreater(len(changed), 1)  # need a multi-file plan
        originals = {f.path: (self.root / f.path).read_bytes()
                     for f in plan.files}
        calls = []

        def fault_on_second(src, dst):
            calls.append(dst)
            if len(calls) == 2:
                raise OSError("injected replace failure")
            import os as _os
            _os.replace(src, dst)

        with self.assertRaises(u.OperationalFailure):
            u.apply_plan(plan, self.root, _replace=fault_on_second)
        for rel, orig in originals.items():
            self.assertEqual((self.root / rel).read_bytes(), orig,
                             f"{rel} not restored")

    def test_unchanged_files_not_rewritten(self):
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        mtimes = {f: (self.root / f).stat().st_mtime_ns
                  for f in ("config.toml", "content/releases.md", "README.md")}
        out = u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        self.assertEqual(out["outcome"], "unchanged")
        self.assertTrue(all(f["status"] == "unchanged" for f in out["files"]))
        for f, m in mtimes.items():
            self.assertEqual((self.root / f).stat().st_mtime_ns, m,
                             f"{f} rewritten on a no-op run")

    def test_apply_preserves_file_mode(self):
        # mkstemp creates 0600 temps; replacement must keep 0644
        readme = self.root / "README.md"
        readme.chmod(0o644)
        u.apply_plan(
            u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.snap),
            self.root)
        self.assertEqual(readme.stat().st_mode & 0o777, 0o644)


    def test_other_repo_targets_only_touch_readme(self):
        for name, target in (("terraphim-ai", u.TargetRepository.TERRAPHIM_AI),
                             ("terraphim-clients", u.TargetRepository.TERRAPHIM_CLIENTS)):
            root = tree(name, Path(self.tmp.name))
            plan = u.plan_updates(root, target, self.snap)
            self.assertEqual({f.path for f in plan.files}, {"README.md"})
            u.apply_plan(plan, root)
            text = (root / "README.md").read_text()
            self.assertEqual(text.count(u.README_MARKER_START), 1)


class HttpTests(unittest.TestCase):
    def test_authorization_scoped_to_github_hosts(self):
        h = u._request_headers("https://api.github.com/repos/x", "tok")
        self.assertEqual(h.get("Authorization"), "Bearer tok")
        for url in ("https://downloads.terraphim.ai/x/stable-v2.json",
                    "https://github.com.evil.example/x",
                    "https://evil.example/x"):
            self.assertNotIn(
                "Authorization", u._request_headers(url, "tok"), url)

    def test_redirect_refused(self):
        seen = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(dict(self.headers))
                self.send_response(301)
                self.send_header("Location", "http://127.0.0.1/other")
                self.end_headers()

            def log_message(self, *a):
                pass

        srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        url = f"http://127.0.0.1:{srv.server_port}/x"
        with self.assertRaises(u.OperationalFailure) as cm:
            u._http_get_json(url, "secret-token", u.time.monotonic() + 30)
        self.assertIn("301", str(cm.exception))
        self.assertNotIn("Authorization", seen[0])


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = tree("terraphim.ai", Path(self.tmp.name))
        self.snap_path = str(FIX / "snapshot" / "complete.json")

    def run_cli(self, *argv):
        return u.main(["--snapshot", self.snap_path, "--root", str(self.root),
                       "--target", "website", *argv])

    def test_check_reports_drift(self):
        self.assertEqual(self.run_cli("--check"), u.EXIT_DRIFT)

    def test_check_clean_after_apply(self):
        self.assertEqual(self.run_cli(), u.EXIT_OK)
        self.assertEqual(self.run_cli("--check"), u.EXIT_OK)

    def test_rejected_exit_code(self):
        code = u.main(["--snapshot", str(FIX / "snapshot" / "downgrade.json"),
                       "--root", str(self.root), "--target", "website"])
        self.assertEqual(code, u.EXIT_REJECTED)

    def test_malformed_snapshot_exit_operational(self):
        bad = Path(self.tmp.name) / "bad.json"
        bad.write_text("[]")
        self.assertEqual(u.main(["--snapshot", str(bad), "--root",
                                 str(self.root), "--target", "website"]),
                         u.EXIT_OPERATIONAL)

    def test_receipt_written(self):
        receipt = Path(self.tmp.name) / "receipt.json"
        self.run_cli("--check", "--receipt", str(receipt))
        body = json.loads(receipt.read_text())
        self.assertEqual(body["receiptType"], "discovery")
        self.assertIn("admitted", body)

        receipt2 = Path(self.tmp.name) / "receipt2.json"
        u.main(["--root", str(self.root), "--target", "website",
                "--snapshot", self.snap_path, "--receipt", str(receipt2)])
        body2 = json.loads(receipt2.read_text())
        self.assertEqual(body2["receiptType"], "update")
        self.assertIn(body2["outcome"], ("applied", "unchanged"))


def later_snapshot(test: unittest.TestCase, checked_at: str) -> Path:
    """complete.json re-dated: same admitted releases, later check time."""
    body = json.loads((FIX / "snapshot" / "complete.json").read_text())
    body["checked_at"] = checked_at
    fd = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    with fd:
        json.dump(body, fd)
    test.addCleanup(Path(fd.name).unlink)
    return Path(fd.name)


class VerificationDateTests(unittest.TestCase):
    """A run whose only difference is the "as of" date is not an update."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = tree("terraphim.ai", Path(self.tmp.name))
        # first run inserts the markers, dated 18 October 2026
        u.apply_plan(u.plan_updates(self.root, u.TargetRepository.WEBSITE,
                                    snapshot("complete.json")), self.root)
        self.later = u.load_snapshot(
            later_snapshot(self, "2026-12-02T11:06:22Z"))

    def readme(self):
        return (self.root / "README.md").read_text()

    def test_date_only_run_plans_no_change(self):
        before = (self.root / "README.md").read_bytes()
        self.assertIn("as of 18 October 2026.", before.decode())
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.later)
        self.assertFalse(plan.changed)
        readme = next(f for f in plan.files if f.path == "README.md")
        self.assertEqual(readme.proposed_bytes, before)

    def test_link_change_rewrites_region_with_new_date(self):
        p = self.root / "README.md"
        p.write_text(p.read_text().replace("[v0.2.7]", "[v0.2.5]"))
        plan = u.plan_updates(self.root, u.TargetRepository.WEBSITE, self.later)
        self.assertTrue(plan.changed)
        u.apply_plan(plan, self.root)
        self.assertIn("[v0.2.7]", self.readme())
        self.assertIn("as of 2 December 2026.", self.readme())
        self.assertNotIn("18 October 2026", self.readme())

    def test_cli_check_clean_on_date_only_difference(self):
        code = u.main(["--snapshot",
                       str(later_snapshot(self, "2026-12-02T11:06:22Z")),
                       "--root", str(self.root), "--target", "website",
                       "--check"])
        self.assertEqual(code, u.EXIT_OK)

    def test_other_repo_targets_date_only_no_change(self):
        for name, target in (("terraphim-ai", u.TargetRepository.TERRAPHIM_AI),
                             ("terraphim-clients",
                              u.TargetRepository.TERRAPHIM_CLIENTS)):
            root = tree(name, Path(self.tmp.name))
            u.apply_plan(u.plan_updates(root, target,
                                        snapshot("complete.json")), root)
            self.assertFalse(u.plan_updates(root, target, self.later).changed)

    def test_mask_only_hides_the_date(self):
        a = b"Verified release links as of 2 December 2026. Core | [v0.2.7] |"
        b = a.replace(b"2 December", b"3 December")
        c = a.replace(b"v0.2.7", b"v0.2.8")
        self.assertEqual(u.mask_verification_date(a),
                         u.mask_verification_date(b))
        self.assertNotEqual(u.mask_verification_date(a),
                            u.mask_verification_date(c))


class MergeBaseCheckTests(unittest.TestCase):
    """--check --base-root: fail only on drift the branch introduced."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        tmp = Path(self.tmp.name)
        self.snap_path = str(FIX / "snapshot" / "complete.json")
        (tmp / "base").mkdir()
        (tmp / "head").mkdir()
        self.base = tree("terraphim.ai", tmp / "base")
        u.apply_plan(u.plan_updates(self.base, u.TargetRepository.WEBSITE,
                                    snapshot("complete.json")), self.base)
        self.receipt = tmp / "receipt.json"

    def make_head(self):
        head = Path(self.tmp.name) / "head" / "terraphim.ai"
        shutil.copytree(self.base, head)
        return head

    def stale(self, root, rel, old, new):
        p = root / rel
        text = p.read_text()
        self.assertIn(old, text)
        p.write_text(text.replace(old, new))

    def check(self, head):
        return u.main(["--snapshot", self.snap_path, "--root", str(head),
                       "--target", "website", "--check",
                       "--base-root", str(self.base),
                       "--receipt", str(self.receipt)])

    def receipt_body(self):
        return json.loads(self.receipt.read_text())

    def test_clean_branch_on_clean_base_passes(self):
        self.assertEqual(self.check(self.make_head()), u.EXIT_OK)
        self.assertEqual(self.receipt_body()["outcome"], "unchanged")

    def test_drift_already_on_merge_base_does_not_fail_branch(self):
        # a release landed after the branch point: base and branch both lag
        self.stale(self.base, "README.md", "[v0.2.7]", "[v0.2.5]")
        head = self.make_head()
        self.assertEqual(self.check(head), u.EXIT_OK)
        body = self.receipt_body()
        self.assertEqual(body["outcome"], "pre-existing-drift")
        self.assertEqual(body["pre_existing_drift"], ["README.md"])
        self.assertEqual(body["introduced_drift"], [])

    def test_branch_date_bump_on_lagging_file_still_pre_existing(self):
        self.stale(self.base, "README.md", "[v0.2.7]", "[v0.2.5]")
        head = self.make_head()
        self.stale(head, "README.md", "18 October 2026", "1 December 2026")
        self.assertEqual(self.check(head), u.EXIT_OK)

    def test_branch_introducing_drift_fails(self):
        head = self.make_head()
        self.stale(head, "config.toml", 'release_version = "1.21.22"',
                   'release_version = "1.21.20"')
        self.assertEqual(self.check(head), u.EXIT_DRIFT)
        self.assertEqual(self.receipt_body()["introduced_drift"],
                         ["config.toml"])

    def test_branch_editing_a_lagging_file_is_held_to_current_releases(self):
        # base already lags; the branch writes another wrong value in the
        # same managed file: that is the branch's drift, not main's
        self.stale(self.base, "README.md", "[v0.2.7]", "[v0.2.5]")
        head = self.make_head()
        self.stale(head, "README.md", "[v0.2.5]", "[v0.2.6]")
        self.assertEqual(self.check(head), u.EXIT_DRIFT)
        self.assertEqual(self.receipt_body()["introduced_drift"],
                         ["README.md"])

    def test_base_root_requires_check(self):
        with self.assertRaises(SystemExit) as cm:
            u.main(["--snapshot", self.snap_path, "--root", str(self.base),
                    "--base-root", str(self.base)])
        self.assertEqual(cm.exception.code, 2)


class VersionTests(unittest.TestCase):
    def test_ordering(self):
        a = u.Version.parse("1.21.22")
        b = u.Version.parse("1.21.3")
        rc4 = u.Version.parse("0.1.0-rc.4")
        rc5 = u.Version.parse("0.1.0-rc.5")
        stable = u.Version.parse("0.1.0")
        self.assertGreater(a, b)
        self.assertGreater(rc5, rc4)
        self.assertGreater(stable, rc5)  # stable > prerelease of same version
        self.assertIsNone(u.Version.parse("not-a-version"))


if __name__ == "__main__":
    unittest.main()
