"""Behavioral regressions for the proposed Omni-CodeX rating pilot.

All fixtures are synthetic. These tests validate software behavior only.
"""

import copy
import errno
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from omni_codex_v1_4_1 import (  # noqa: E402
    MAX_EVIDENCE_BYTES,
    PROTOCOL_ID,
    ValidationError,
    analyze,
    formula_overlap,
    rating,
    review_receipt,
)

CONDITIONS = (
    ("EXP_01", "scientific_formula"),
    ("EXP_01", "random_sequence"),
    ("EXP_01", "artistic_symbolic"),
    ("EXP_02", "scientific_text"),
    ("EXP_02", "spiritual_philosophical_text"),
    ("EXP_02", "linguistic_symbolic_text"),
    ("EXP_03", "scientific_form"),
    ("EXP_03", "spiritual_form"),
    ("EXP_03", "symbolic_linguistic_form"),
)


def make_rows(participants=("P1", "P2")):
    rows = []
    for participant in participants:
        for exp, category in CONDITIONS:
            row = {
                "participant_id": participant,
                "stimulus_id": category,
                "experiment_id": exp,
                "stimulus_category": category,
                "score_1": 3,
                "score_2": 3,
                "score_3": 3,
                "score_4": 3,
                "score_5": 3 if exp == "EXP_03" else "",
                "perceived_register": "mixed" if exp == "EXP_02" else "",
            }
            rows.append(row)
    return rows


def report(rows, **kwargs):
    arguments = {
        "data_kind": "SYNTHETIC_DEMO",
        "protocol_id": PROTOCOL_ID,
        "design": "within_participant",
    }
    arguments.update(kwargs)
    return analyze(rows, **arguments)


class ValidationTests(unittest.TestCase):
    def test_explicit_protocol_provenance_and_design(self):
        for field, value in (
            ("protocol_id", "ORIGINAL_FORCED_CHOICE"),
            ("data_kind", "VERIFIED"),
            ("data_kind", []),
            ("design", "automatic"),
            ("include_composite", 1),
        ):
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValidationError) as caught:
                    report([], **{field: value})
                self.assertEqual(caught.exception.field, field)
                self.assertIsNone(caught.exception.row)

    def test_required_keyword_arguments(self):
        with self.assertRaises(TypeError):
            analyze([])

    def test_invalid_rows_and_records_have_context(self):
        for value in (None, "not rows", {}, 5):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                report(value)
        with self.assertRaises(ValidationError) as caught:
            report([None])
        self.assertEqual(caught.exception.row, 1)
        self.assertEqual(caught.exception.field, "row")

    def test_missing_and_unknown_fields(self):
        rows = make_rows()
        del rows[0]["score_2"]
        with self.assertRaises(ValidationError) as caught:
            report(rows)
        self.assertEqual((caught.exception.row, caught.exception.field), (1, "score_2"))
        rows = make_rows()
        rows[0]["scroe_1"] = 3
        with self.assertRaisesRegex(ValidationError, "scroe_1"):
            report(rows)

    def test_bad_experiment_or_category_types(self):
        for field, value in (
            ("experiment_id", []), ("experiment_id", "EXP_00"),
            ("stimulus_category", None), ("stimulus_category", "spiritual_form"),
        ):
            with self.subTest(field=field, value=value):
                rows = make_rows()
                rows[0][field] = value
                with self.assertRaises(ValidationError) as caught:
                    report(rows)
                self.assertEqual((caught.exception.row, caught.exception.field), (1, field))

    def test_identifier_whitespace_rejected_before_grouping(self):
        for field in ("participant_id", "stimulus_id"):
            for value in ("P1 ", " P1", "", " ", None, True, "P\u200b1"):
                with self.subTest(field=field, value=value):
                    rows = make_rows()
                    rows[0][field] = value
                    with self.assertRaises(ValidationError) as caught:
                        report(rows)
                    self.assertEqual(caught.exception.field, field)

    def test_case_sensitive_identifiers_remain_distinct(self):
        result = report(make_rows(participants=("P1", "p1")))
        self.assertEqual(result["coverage"]["all_experiments"]["participant_union_count"], 2)

    def test_duplicate_trial_rejected(self):
        rows = make_rows()
        rows.append(copy.deepcopy(rows[0]))
        with self.assertRaisesRegex(ValidationError, "duplicate participant/experiment/stimulus"):
            report(rows)

    def test_stimulus_category_conflict_rejected(self):
        rows = make_rows()
        rows[9]["stimulus_category"] = "random_sequence"
        with self.assertRaisesRegex(ValidationError, "different category"):
            report(rows)

    def test_integer_csv_representations(self):
        for value in (3, 3.0, "3", "3.0", "3e0", " 3 ", Decimal("3.00")):
            with self.subTest(value=value):
                self.assertEqual(rating(value), 3)
                self.assertIsInstance(rating(value), int)

    def test_nonordinal_and_missing_ratings_rejected(self):
        for value in (
            True, False, None, [], {}, "", " ", "word", "nan", "inf", "-inf",
            float("nan"), float("inf"), float("-inf"), 0, 6, 2.5, "3.5", Decimal("2.1"),
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError) as caught:
                    rating(value, field="score_2", row=7)
                self.assertEqual((caught.exception.row, caught.exception.field), (7, "score_2"))

    def test_superset_score_five_rules(self):
        rows = make_rows()
        del rows[0]["score_5"]
        rows[1]["score_5"] = None
        rows[3]["score_5"] = "  "
        self.assertEqual(report(rows)["observation_count"], 18)
        for index in (0, 3):
            with self.subTest(experiment=rows[index]["experiment_id"]):
                bad = make_rows()
                bad[index]["score_5"] = 3
                with self.assertRaisesRegex(ValidationError, "score_5"):
                    report(bad)

    def test_exp_two_categorical_register_required(self):
        for value in (None, "", 3, "objective", "Spiritual"):
            with self.subTest(value=value):
                rows = make_rows()
                rows[3]["perceived_register"] = value
                with self.assertRaisesRegex(ValidationError, "perceived_register"):
                    report(rows)
        rows = make_rows()
        rows[0]["perceived_register"] = "scientific"
        with self.assertRaisesRegex(ValidationError, "outside EXP_02"):
            report(rows)

    def test_exp_three_requires_all_five_revised_ratings(self):
        rows = make_rows()
        del rows[6]["score_5"]
        with self.assertRaises(ValidationError) as caught:
            report(rows)
        self.assertEqual((caught.exception.row, caught.exception.field), (7, "score_5"))


class AnalysisTests(unittest.TestCase):
    def test_default_report_has_no_composite(self):
        result = report(make_rows())
        self.assertEqual(result["indices"], {"R_index": 3, "Mn_index": 3, "Tr_index": 3})
        self.assertEqual(result["composite"]["status"], "NOT_REQUESTED")
        self.assertIsNone(result["composite"]["sum"])
        self.assertEqual(result["proof_status"], "NOT_PROOF")
        self.assertFalse(result["scientific_validation"])
        self.assertFalse(result["original_exp03_forced_choice_supported"])
        self.assertEqual(result["author_declarations"]["article_6"]["status"], "AUTHOR_DECLARED_UNVERIFIED_METADATA")
        json.dumps(result, allow_nan=False)

    def test_opt_in_complete_within_participant_composite(self):
        result = report(make_rows(), include_composite=True)
        self.assertEqual(result["composite"]["sum"], 9)
        self.assertEqual(result["composite"]["mean"], 3)
        self.assertEqual(result["composite"]["status"], "UNVALIDATED_WITHIN_PARTICIPANT_DESCRIPTIVE_COMPOSITE")
        self.assertEqual(result["coverage"]["all_experiments"]["participant_intersection_count"], 2)

    def test_participant_weighting_differs_from_raw_trial_distribution(self):
        rows = make_rows()
        rows[0]["score_1"] = 1
        rows[9]["score_1"] = 5
        for stimulus in ("extra_a", "extra_b"):
            extra = copy.deepcopy(rows[9])
            extra["stimulus_id"] = stimulus
            rows.append(extra)
        result = report(rows)
        cell = result["categories"]["EXP_01"]["scientific_formula"]
        # Equal participant mean is (1 + 5)/2 = 3; pooled trial mean would be 4.
        self.assertEqual(cell["mean"], 3)
        self.assertEqual((cell["participant_count"], cell["trial_count"]), (2, 4))
        raw = cell["items"]["score_1"]["raw_ordinal_distribution"]
        self.assertEqual(raw["denominator_n"], 4)
        self.assertEqual(raw["denominator"], "observed_trials_for_this_item_in_this_cell")
        self.assertEqual(raw["counts"], {"1": 1, "2": 0, "3": 0, "4": 0, "5": 3})

    def test_missing_condition_suppresses_index_and_composite(self):
        rows = [row for row in make_rows() if row["stimulus_category"] != "symbolic_linguistic_form"]
        result = report(rows, include_composite=True)
        self.assertIsNone(result["indices"]["Tr_index"])
        self.assertEqual(result["index_details"]["EXP_03"]["status"], "SUPPRESSED_MISSING_CONDITIONS")
        self.assertIsNone(result["composite"]["sum"])
        self.assertEqual(result["composite"]["status"], "SUPPRESSED_MISSING_CONDITIONS")
        self.assertEqual(result["categories"]["EXP_03"]["symbolic_linguistic_form"]["trial_count"], 0)

    def test_disjoint_cells_suppress_within_participant_indices(self):
        rows = make_rows(participants=("P1",))
        for index, row in enumerate(rows):
            row["participant_id"] = f"P{index}"
        result = report(rows, include_composite=True)
        self.assertEqual(result["indices"], {"R_index": None, "Mn_index": None, "Tr_index": None})
        coverage = result["coverage"]["all_experiments"]
        self.assertEqual((coverage["participant_union_count"], coverage["participant_intersection_count"]), (9, 0))
        self.assertFalse(coverage["same_participant_set_in_all_cells"])
        self.assertEqual(result["composite"]["status"], "SUPPRESSED_UNMATCHED_COHORTS")

    def test_unmatched_composite_is_explicitly_unvalidated(self):
        rows = make_rows(participants=("P1",))
        for index, row in enumerate(rows):
            row["participant_id"] = f"P{index}"
        result = report(rows, design="unmatched_descriptive", include_composite=True)
        self.assertEqual(result["composite"]["sum"], 9)
        self.assertEqual(result["composite"]["status"], "UNVALIDATED_UNMATCHED_DESCRIPTIVE_COMPOSITE")

    def test_matching_within_experiments_is_not_matching_across_experiments(self):
        rows = make_rows(participants=("P1",))
        for row in rows:
            row["participant_id"] = row["experiment_id"]
        result = report(rows, include_composite=True)
        self.assertEqual(result["indices"], {"R_index": 3, "Mn_index": 3, "Tr_index": 3})
        self.assertEqual(result["composite"]["status"], "SUPPRESSED_UNMATCHED_COHORTS")
        self.assertIsNone(result["composite"]["sum"])

    def test_reversed_order_contrast_remains_negative(self):
        rows = make_rows()
        for row in rows:
            if row["stimulus_category"] == "scientific_formula":
                row["score_1"] = 2
            elif row["stimulus_category"] == "random_sequence":
                row["score_1"] = 4
        contrast = report(rows)["contrasts"]["EXP_01_scientific_formula_minus_random_sequence"]
        self.assertEqual(contrast["value"], -2)
        self.assertEqual(contrast["statistical_significance"], "NOT_TESTED")

    def test_contrast_suppressed_for_mismatched_within_cohorts(self):
        rows = make_rows()
        rows[0]["participant_id"] = "NEW_PARTICIPANT"
        contrast = report(rows)["contrasts"]["EXP_01_scientific_formula_minus_random_sequence"]
        self.assertIsNone(contrast["value"])
        self.assertEqual(contrast["status"], "SUPPRESSED_UNMATCHED_COHORTS")

    def test_empty_input_has_no_numeric_composite(self):
        result = report([], include_composite=True)
        self.assertEqual(result["observation_count"], 0)
        self.assertTrue(all(value is None for value in result["indices"].values()))
        self.assertIsNone(result["composite"]["mean"])
        self.assertFalse(result["coverage"]["all_experiments"]["all_cells_observed"])

    def test_generator_input_and_categorical_counts(self):
        result = report(iter(make_rows()))
        counts = result["categories"]["EXP_02"]["scientific_text"]["perceived_register_distribution"]
        self.assertEqual(counts["denominator_n"], 2)
        self.assertEqual(counts["counts"]["mixed"], 2)


class FormulaTests(unittest.TestCase):
    def test_complete_normalized_lines_match(self):
        result = formula_overlap(
            "Heading\nO = S × D × J\nE = mc^2", "Title\nO=S×D×L\nE=mc^2",
            iter([("O=S×D×J", "O=S×D×L")]),
        )
        self.assertTrue(result["checks"][0]["present_in_both"])
        self.assertEqual(result["semantic_equivalence"], "NOT_EVALUATED")

    def test_blank_or_malformed_registry_rejected(self):
        for registry in ([], iter([]), [("", " ")], [("E=x",)], [("E=x", 3)], "E=x", None):
            with self.subTest(registry=repr(registry)), self.assertRaises(ValidationError):
                formula_overlap("E=x", "E=x", registry)

    def test_substring_and_prose_do_not_match(self):
        for text in ("E=mc^20", "We use E=mc^2 today", "**E=mc^2**"):
            with self.subTest(text=text):
                result = formula_overlap(text, text, [("E=mc^2", "E=mc^2")])
                self.assertFalse(result["checks"][0]["present_in_both"])

    def test_lines_are_not_joined_and_registry_is_single_line(self):
        result = formula_overlap("E=\nmc^2", "E=\nmc^2", [("E=mc^2", "E=mc^2")])
        self.assertFalse(result["checks"][0]["present_in_both"])
        with self.assertRaises(ValidationError):
            formula_overlap("E=mc^2", "E=mc^2", [("E=\nmc^2", "E=mc^2")])

    def test_text_types_and_semantic_variants_are_not_assumed(self):
        with self.assertRaises(ValidationError):
            formula_overlap(None, "E=x", [("E=x", "E=x")])
        result = formula_overlap("E=mc²", "E=mc²", [("E=mc^2", "E=mc^2")])
        self.assertFalse(result["checks"][0]["present_in_both"])


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.source = self.root / "source.py"
        self.source.write_text("value = 3\n", encoding="utf-8")
        self.prompt = self.root / "prompt.txt"
        self.prompt.write_text("Review the supplied source.\n", encoding="utf-8")
        self.response = self.root / "response.txt"
        self.response.write_text("Synthetic test fixture, not a genuine external review.\n", encoding="utf-8")

    def receipt(self, **overrides):
        arguments = {
            "provider": "Kimi", "source_paths": [self.source],
            "prompt_path": self.prompt, "response_path": self.response,
            "scope": "Synthetic unit-test source only",
        }
        arguments.update(overrides)
        return review_receipt(**arguments)

    def test_receipt_hashes_actual_source_prompt_and_response(self):
        result = self.receipt(run_url="https://example.org/run/123")
        for actual, path in ((result["sources"][0], self.source), (result["prompt"], self.prompt), (result["response"], self.response)):
            self.assertEqual(actual["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertEqual(actual["size_bytes"], path.stat().st_size)
        self.assertEqual(result["provider_identity"], "NOT_AUTHENTICATED")
        self.assertEqual(result["status"], "FILE_DIGESTS_COMPUTED_ATTRIBUTION_UNVERIFIED")

    def test_changed_source_changes_receipt_hash(self):
        first = self.receipt()
        self.source.write_text("value = 4\n", encoding="utf-8")
        self.assertNotEqual(first["sources"][0]["sha256"], self.receipt()["sources"][0]["sha256"])

    def test_empty_nontext_and_oversized_response_rejected(self):
        for data in (b" \n\t", b"\xff\xfe", b"x" * (MAX_EVIDENCE_BYTES + 1)):
            with self.subTest(length=len(data)):
                self.response.write_bytes(data)
                with self.assertRaisesRegex(ValidationError, "response_path"):
                    self.receipt()

    def test_invalid_sources_scope_and_urls_rejected(self):
        for override in (
            {"source_paths": []}, {"source_paths": iter([])},
            {"source_paths": [self.source, self.source]},
            {"source_paths": [self.root]}, {"source_paths": [self.root / "missing.py"]},
            {"scope": " "}, {"provider": "AuthenticatedKimi"},
            {"run_url": "file:///tmp/review"},
            {"conversation_url": "https://user:password@example.org/review"},
        ):
            with self.subTest(override=override), self.assertRaises(ValidationError):
                self.receipt(**override)


class CLITests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.input_path = self.root / "ratings.csv"
        self.input_path.write_bytes((ROOT / "examples" / "synthetic_ratings.csv").read_bytes())
        self.command = [
            sys.executable, str(ROOT / "src" / "omni_codex_v1_4_1.py"),
            "analyze", str(self.input_path),
            "--protocol-id", PROTOCOL_ID, "--data-kind", "SYNTHETIC_DEMO",
            "--design", "within_participant",
        ]

    def run_cli(self, *extra):
        return subprocess.run(self.command + list(extra), capture_output=True, text=True, check=False)

    def test_example_csv_stdout_is_valid_json(self):
        completed = self.run_cli()
        self.assertEqual(completed.returncode, 0, completed.stderr)
        data = json.loads(completed.stdout)
        self.assertEqual(data["observation_count"], 18)
        self.assertEqual(data["composite"]["status"], "NOT_REQUESTED")
        self.assertAlmostEqual(data["indices"]["R_index"], 19 / 6)
        self.assertAlmostEqual(data["indices"]["Mn_index"], 23 / 6)
        self.assertAlmostEqual(data["indices"]["Tr_index"], 23 / 6)

    def test_existing_output_refused_unless_explicit_overwrite(self):
        output = self.root / "result.json"
        output.write_text("KEEP THIS\n", encoding="utf-8")
        completed = self.run_cli("--output", str(output))
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(output.read_text(), "KEEP THIS\n")
        completed = self.run_cli("--output", str(output), "--overwrite", "--include-composite")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        data = json.loads(output.read_text())
        self.assertAlmostEqual(data["composite"]["sum"], 65 / 6)

    def test_input_csv_cannot_be_overwritten(self):
        original = self.input_path.read_bytes()
        completed = self.run_cli("--output", str(self.input_path), "--overwrite")
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(self.input_path.read_bytes(), original)

    def test_hardlink_to_input_csv_cannot_be_overwritten(self):
        original = self.input_path.read_bytes()
        alias = self.root / "hardlink_output.json"
        try:
            os.link(self.input_path, alias)
        except OSError as exc:
            if exc.errno in {errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP}:
                self.skipTest("Filesystem does not support hard links")
            raise
        completed = self.run_cli("--output", str(alias), "--overwrite")
        self.assertEqual(completed.returncode, 2)
        self.assertIn("file aliases", completed.stderr)
        self.assertEqual(self.input_path.read_bytes(), original)
        self.assertEqual(alias.read_bytes(), original)

    def test_malformed_csv_input_is_error(self):
        for payload, expected in (
            (b"participant_id,participant_id\nP1,P2\n", "duplicate columns"),
            (b"\xff\xfe\x00", "UTF-8 CSV"),
        ):
            with self.subTest(expected=expected):
                self.input_path.write_bytes(payload)
                completed = self.run_cli()
                self.assertEqual(completed.returncode, 2)
                self.assertIn(expected, completed.stderr)
                self.assertEqual(completed.stdout, "")
                self.assertNotIn("Traceback", completed.stderr)


if __name__ == "__main__":
    unittest.main()
