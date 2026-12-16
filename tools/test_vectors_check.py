"""Regression tests for the appendix comparison used by vectors-check."""
from pathlib import Path
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import vectors_check


class GeneratorVectorTests(unittest.TestCase):
    def test_every_header_starts_a_new_block(self):
        text = ("==== TLS13_TURBOSHAKE256 ====\nTH_CH: abcd\n"
                "==== DUPLEX ====\nTH_CH: 1234\n"
                "==== FUTURE PROFILE ====\nTH_CH: 5678\n")
        self.assertEqual(vectors_check.from_generator(text), {
            ("TLS13_TURBOSHAKE256", "TH_CH"): "abcd",
            ("DUPLEX", "TH_CH"): "1234",
            ("FUTURE PROFILE", "TH_CH"): "5678",
        })

    def test_duplicate_generator_value_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate.*DUPLEX.*TH_CH"):
            vectors_check.from_generator("==== DUPLEX ====\nTH_CH: abcd\nTH_CH: abcd\n")


class StackVectorTests(unittest.TestCase):
    def test_go_stack_accepts_duplex_profile(self):
        text = json.dumps({"profiles": [{"profile": "DUPLEX", "vectors": [
            {"name": "c_hs_traffic", "output": "abcd"}]}]})
        self.assertEqual(vectors_check.from_go_stack(text), {
            ("DUPLEX", "c_hs_traffic"): "abcd",
        })

    def go_text(self, vectors):
        return json.dumps({"profiles": [{"profile": "TLS13_SHAKE256",
                                         "vectors": vectors}]})

    def test_formats_preserve_names_and_profiles(self):
        name = 'write_iv  = key_block[16..28]'
        expected = {("TLS13_SHAKE256", name): "abcd"}
        self.assertEqual(vectors_check.from_go_stack(self.go_text([
            {"name": name, "output": "abcd"}])), expected)
        self.assertEqual(vectors_check.from_rust(
            f"TLS13_SHAKE256\t{name}\tabcd\n"), expected)

    def test_duplicate_values_are_rejected(self):
        vector = {"name": "TH_CH", "output": "abcd"}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            vectors_check.from_go_stack(self.go_text([vector, vector]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            vectors_check.from_rust("TLS13_SHAKE256\tTH_CH\tabcd\n" * 2)

    def test_malformed_values_are_rejected(self):
        for value in ("", "abc", "not-hex"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    vectors_check.from_go_stack(self.go_text([
                        {"name": "TH_CH", "output": value}]))
                with self.assertRaises(ValueError):
                    vectors_check.from_rust(f"TLS13_SHAKE256\tTH_CH\t{value}")
        with self.assertRaises(ValueError):
            vectors_check.from_rust("unexpected output")


class DraftVectorTests(unittest.TestCase):
    def block(self, profile="TLS13_SHAKE256", values="TH_CH:\n  abcd"):
        return f"## {profile} Vectors\n\n~~~~\n{values}\n~~~~\n"

    def test_duplicate_label_rejected(self):
        text = self.block(values="TH_CH:\n  deadbeef\nTH_CH:\n  abcd")
        with self.assertRaisesRegex(ValueError, "duplicate.*TLS13_SHAKE256.*TH_CH"):
            vectors_check.from_draft(text)

    def test_additional_fenced_block_in_profile(self):
        text = self.block() + '\n~~~~\nc_hs_traffic (PSK-only):\n  deadbeef\n~~~~\n'
        self.assertEqual(vectors_check.from_draft(text), {
            ('TLS13_SHAKE256', 'TH_CH'): 'abcd',
            ('TLS13_SHAKE256', 'c_hs_traffic (PSK-only)'): 'deadbeef',
        })

    def test_duplicate_in_additional_fenced_block_rejected(self):
        text = self.block() + '\n~~~~\nTH_CH:\n  abcd\n~~~~\n'
        with self.assertRaisesRegex(ValueError, 'duplicate.*TLS13_SHAKE256.*TH_CH'):
            vectors_check.from_draft(text)

    def test_fenced_block_after_appendix_is_ignored(self):
        text = self.block() + '\n# Next appendix\n\n~~~~\nexample:\n  abcd\n~~~~\n'
        self.assertEqual(vectors_check.from_draft(text), {
            ('TLS13_SHAKE256', 'TH_CH'): 'abcd',
        })

    def test_fenced_block_under_subsection_is_ignored(self):
        for heading in ('## Notes', '### Example'):
            with self.subTest(heading=heading):
                text = (self.block() + f'\n{heading}\n\n~~~~\nexample:\n'
                        '  abcd\n~~~~\n')
                self.assertEqual(vectors_check.from_draft(text), {
                    ('TLS13_SHAKE256', 'TH_CH'): 'abcd',
                })

    def test_duplicate_profile_block_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate.*TLS13_SHAKE256.*TH_CH"):
            vectors_check.from_draft(self.block() + self.block())

    def test_same_label_in_different_profiles_allowed(self):
        values = vectors_check.from_draft(
            self.block() + self.block(profile="TLS13_TURBOSHAKE256"))
        self.assertEqual(values, {
            ("TLS13_SHAKE256", "TH_CH"): "abcd",
            ("TLS13_TURBOSHAKE256", "TH_CH"): "abcd",
        })

    def test_duplex_anchor_selects_its_own_block(self):
        for content in ("TH_CH: 1234", "TH_CH:\n  1234"):
            with self.subTest(content=content):
                text = (self.block(profile="TLS13_TURBOSHAKE256")
                        + "\n## Duplex Test Vectors {#duplex-vectors}\n\n~~~~\n"
                        + content + "\n~~~~\n")
                self.assertEqual(vectors_check.from_draft(text), {
                    ("TLS13_TURBOSHAKE256", "TH_CH"): "abcd",
                    ("DUPLEX", "TH_CH"): "1234",
                })

    def test_duplex_values_only_inside_fences(self):
        text = ("## Test Vectors {#duplex-vectors}\n\nNote target_kdf: 0100\n"
                "~~~~\nTH_CH: abcd\n~~~~\nTH_CH: 1234\n"
                "~~~~\ntarget_kdf:\n  0100\n~~~~\nNote target_kdf: 0100\n"
                "\n# Next appendix\n~~~~\nTH_CH: 5678\n~~~~\n")
        self.assertEqual(vectors_check.from_draft(text), {
            ("DUPLEX", "TH_CH"): "abcd", ("DUPLEX", "target_kdf"): "0100",
        })

    def test_duplex_unfenced_values_are_ignored(self):
        text = "## Test Vectors {#duplex-vectors}\n\nNote target_kdf: 0100\n"
        self.assertEqual(vectors_check.from_draft(text), {})

    def test_duplex_inline_values_inside_fence(self):
        text = "## Test Vectors {#duplex-vectors}\n~~~~\nTH_CH: abcd\n~~~~\n"
        self.assertEqual(vectors_check.from_draft(text), {("DUPLEX", "TH_CH"): "abcd"})

    def test_duplicate_duplex_value_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate.*DUPLEX.*TH_CH"):
            vectors_check.from_draft("## Vectors {#duplex-vectors}\n~~~~\n"
                                     "TH_CH: abcd\nTH_CH: abcd\n~~~~\n")

    def test_cli_rejects_duplicate_even_when_last_value_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = Path(tmp) / "draft.md"
            generator = Path(tmp) / "generator.txt"
            draft.write_text(self.block(values="TH_CH:\n  deadbeef\nTH_CH:\n  abcd"))
            generator.write_text("==== TLS13_SHAKE256 ====\nTH_CH: abcd\n")
            result = subprocess.run([
                sys.executable, str(Path(vectors_check.__file__)),
                "--draft", str(draft), "--go-out", str(generator),
                "--py-out", str(generator),
            ], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("duplicate", result.stderr)
        self.assertIn("TLS13_SHAKE256", result.stderr)
        self.assertIn("TH_CH", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class DuplexComparisonTests(unittest.TestCase):
    xof = "==== TLS13_TURBOSHAKE256 ====\nTH_CH: abcd\n"
    duplex = "==== DUPLEX ====\nTH_CH: 1234\n"
    draft_xof = "## TLS13_TURBOSHAKE256 Vectors\n~~~~\nTH_CH:\n  abcd\n~~~~\n"
    draft_duplex = "## Duplex Vectors {#duplex-vectors}\n~~~~\nTH_CH: 1234\n~~~~\n"

    def check(self, go, py, draft, optional=None):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / name for name in ("go.txt", "py.txt", "draft.md")]
            for path, text in zip(paths, (go, py, draft)):
                path.write_text(text)
            argv = ["vectors_check.py", "--go-out", str(paths[0]),
                    "--py-out", str(paths[1]), "--draft", str(paths[2])]
            output = io.StringIO()
            with patch.object(sys, "argv", argv), \
                    patch.object(vectors_check, "optional_sources", return_value=optional or {}), \
                    contextlib.redirect_stdout(output):
                result = vectors_check.main()
            return result, output.getvalue()

    def test_separate_duplex_summary_and_xof_only_rust(self):
        result, output = self.check(self.xof + self.duplex, self.xof + self.duplex,
                                    self.draft_xof + self.draft_duplex,
                                    {"Go TLS stack": {("TLS13_TURBOSHAKE256", "TH_CH"): "abcd",
                                                      ("DUPLEX", "TH_CH"): "1234"},
                                     "Rust (altkdf-rs)": {("TLS13_TURBOSHAKE256", "TH_CH"): "abcd"}})
        self.assertEqual(result, 0, output)
        self.assertIn("Go, Python, Go TLS stack, Rust (altkdf-rs) and the appendix agree on all 1 values", output)
        self.assertIn("DUPLEX: Go, Python, Go TLS stack and the appendix agree on all 1 values", output)

    def test_installed_go_stack_must_match_duplex(self):
        for duplex in ({}, {("DUPLEX", "TH_CH"): "5678"}):
            with self.subTest(duplex=duplex):
                result, output = self.check(self.xof + self.duplex, self.xof + self.duplex,
                                            self.draft_xof + self.draft_duplex,
                                            {"Go TLS stack": {
                                                ("TLS13_TURBOSHAKE256", "TH_CH"): "abcd", **duplex}})
                self.assertEqual(result, 1, output)
                self.assertIn("DUPLEX TH_CH: Go TLS stack=", output)

    def test_missing_duplex_appendix_is_a_failure_with_xof_agreement(self):
        result, output = self.check(self.xof + self.duplex, self.xof + self.duplex, self.draft_xof)
        self.assertEqual(result, 1, output)
        self.assertIn("agree on all 1 values", output)
        self.assertIn("DUPLEX: 1 values; comparison failed", output)
        self.assertIn("DUPLEX TH_CH", output)
        self.assertIn("appendix=(missing)", output)

    def test_missing_duplex_generator_is_a_failure(self):
        result, output = self.check(self.xof + self.duplex, self.xof,
                                    self.draft_xof + self.draft_duplex)
        self.assertEqual(result, 1, output)
        self.assertIn("DUPLEX TH_CH", output)
        self.assertIn("Python=(missing)", output)

    def test_duplex_cannot_be_absent_everywhere(self):
        result, output = self.check(self.xof, self.xof, self.draft_xof)
        self.assertEqual(result, 1, output)
        self.assertIn("DUPLEX", output)
        self.assertIn("missing", output)

    def test_duplex_mismatch_is_reported_under_duplex(self):
        result, output = self.check(self.xof + self.duplex,
                                    self.xof + self.duplex.replace("1234", "5678"),
                                    self.draft_xof + self.draft_duplex)
        self.assertEqual(result, 1, output)
        self.assertIn("DUPLEX TH_CH: Python=5678 appendix=1234", output)
        self.assertIn("agree on all 1 values", output)


if __name__ == "__main__":
    unittest.main()
