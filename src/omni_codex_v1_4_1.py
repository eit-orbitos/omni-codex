"""Omni-CodeX 1.4.1-rc1: descriptive analysis of a revised rating pilot.

Authors: Mr. Toni Mladenovski and Mihail Mladenski / NOVA Q / EIT.

This module implements OMNI_RATING_PILOT_V1, an explicitly revised, proposed
protocol. It does not implement the original EXP_03 forced-choice questionnaire.
The summaries are unvalidated descriptions of supplied ordinal responses.
NOT_PROOF: no physical, spiritual, causal, or psychometric validation follows.

Python 3.10 or later. Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import mean
from typing import Any
from urllib.parse import urlparse


__version__ = "1.4.1-rc1"
PROTOCOL_ID = "OMNI_RATING_PILOT_V1"
DATA_KINDS = ("SYNTHETIC_DEMO", "HUMAN_REPORTED_UNVERIFIED")
DESIGNS = ("within_participant", "unmatched_descriptive")
CATEGORIES = {
    "EXP_01": ("scientific_formula", "random_sequence", "artistic_symbolic"),
    "EXP_02": (
        "scientific_text", "spiritual_philosophical_text", "linguistic_symbolic_text"
    ),
    "EXP_03": ("scientific_form", "spiritual_form", "symbolic_linguistic_form"),
}
PRIMARY = {"EXP_01": "score_1", "EXP_02": "score_2", "EXP_03": "score_3"}
INDEX_NAMES = {"EXP_01": "R_index", "EXP_02": "Mn_index", "EXP_03": "Tr_index"}
ITEM_COUNTS = {"EXP_01": 4, "EXP_02": 4, "EXP_03": 5}
REGISTERS = ("scientific", "spiritual", "symbolic", "mixed", "unsure")
ID_FIELDS = ("participant_id", "stimulus_id", "experiment_id", "stimulus_category")
CSV_FIELDS = ID_FIELDS + tuple(f"score_{i}" for i in range(1, 6)) + ("perceived_register",)
ALLOWED_FIELDS = frozenset(CSV_FIELDS)
REQUIRED_COMMON_FIELDS = frozenset(ID_FIELDS + tuple(f"score_{i}" for i in range(1, 5)))
FORMULA_LINE_BREAKS = frozenset("\r\n\v\f\x1c\x1d\x1e\x85\u2028\u2029")
MAX_EVIDENCE_BYTES = 10 * 1024 * 1024


class ValidationError(ValueError):
    """Invalid input with a field name and, for observations, a one-based row.

    Row numbers count data records; CSV row 1 is normally physical line 2.
    Messages do not include a complete participant record.
    """

    def __init__(self, field: str, message: str, row: int | None = None):
        self.field = field
        self.row = row
        context = "input" if row is None else f"row {row}"
        super().__init__(f"{context}, field {field}: {message}")


def _choice(value: Any, allowed: Iterable[str], field: str, row: int | None = None) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise ValidationError(field, "expected one of: " + ", ".join(allowed), row)
    return value


def _identifier(value: Any, field: str, row: int) -> str:
    if not isinstance(value, str) or not value:
        raise ValidationError(field, "expected a nonempty string", row)
    if value != value.strip():
        raise ValidationError(field, "leading or trailing whitespace is not allowed", row)
    if any(unicodedata.category(char).startswith("C") for char in value):
        raise ValidationError(field, "control or format characters are not allowed", row)
    # IDs are intentionally case-sensitive and otherwise kept exactly as supplied.
    return value


def rating(value: Any, *, field: str = "rating", row: int | None = None) -> int:
    """Read one ordinal integer from 1 through 5.

    Built-in integers/floats, Decimal values, and CSV numeric strings are
    accepted when finite and integral; e.g. '3', '3.0', and '3e0' all mean 3.
    Booleans, fractional values, missing values, and arbitrary objects fail.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValidationError(field, "expected an integer rating from 1 to 5", row)
    try:
        parsed = Decimal(value.strip() if isinstance(value, str) else str(value))
    except (InvalidOperation, ValueError, OverflowError):
        raise ValidationError(field, "expected an integer rating from 1 to 5", row) from None
    if not parsed.is_finite() or parsed < 1 or parsed > 5 or parsed != parsed.to_integral_value():
        raise ValidationError(field, "expected a finite integer rating from 1 to 5", row)
    return int(parsed)


def _blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _validated_rows(rows: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    if isinstance(rows, (str, bytes, Mapping)):
        raise ValidationError("rows", "expected an iterable of observation mappings")
    try:
        iterator = iter(rows)
    except TypeError:
        raise ValidationError("rows", "expected an iterable of observation mappings") from None

    observations: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()
    stimulus_categories: dict[tuple[str, str], str] = {}
    for row_number, source in enumerate(iterator, 1):
        if not isinstance(source, Mapping):
            raise ValidationError("row", "expected an observation mapping", row_number)
        for field in source:
            if not isinstance(field, str) or field not in ALLOWED_FIELDS:
                name = field if isinstance(field, str) else "<extra_or_nonstring_column>"
                raise ValidationError(name, "unsupported field", row_number)
        for field in sorted(REQUIRED_COMMON_FIELDS):
            if field not in source:
                raise ValidationError(field, "required field is missing", row_number)

        exp = _choice(source["experiment_id"], CATEGORIES, "experiment_id", row_number)
        category = _choice(
            source["stimulus_category"], CATEGORIES[exp], "stimulus_category", row_number
        )
        participant = _identifier(source["participant_id"], "participant_id", row_number)
        stimulus = _identifier(source["stimulus_id"], "stimulus_id", row_number)
        trial_key = (participant, exp, stimulus)
        if trial_key in seen:
            raise ValidationError("stimulus_id", "duplicate participant/experiment/stimulus trial", row_number)
        stimulus_key = (exp, stimulus)
        if stimulus_key in stimulus_categories and stimulus_categories[stimulus_key] != category:
            raise ValidationError("stimulus_category", "stimulus has a different category in another row", row_number)

        result = {
            "participant_id": participant,
            "stimulus_id": stimulus,
            "experiment_id": exp,
            "stimulus_category": category,
        }
        for index in range(1, ITEM_COUNTS[exp] + 1):
            field = f"score_{index}"
            if field not in source:
                raise ValidationError(field, "required field is missing", row_number)
            result[field] = rating(source[field], field=field, row=row_number)
        if exp != "EXP_03" and not _blank(source.get("score_5")):
            raise ValidationError("score_5", "must be blank or absent for this experiment", row_number)
        if exp == "EXP_02":
            result["perceived_register"] = _choice(
                source.get("perceived_register"), REGISTERS, "perceived_register", row_number
            )
        elif not _blank(source.get("perceived_register")):
            raise ValidationError("perceived_register", "must be blank or absent outside EXP_02", row_number)

        seen.add(trial_key)
        stimulus_categories[stimulus_key] = category
        observations.append(result)
    return observations


def _coverage(sets_by_cell: Mapping[str, set[str]]) -> dict[str, Any]:
    cells = list(sets_by_cell.values())
    union = set().union(*cells)
    intersection = set.intersection(*cells) if cells else set()
    same_set = all(values == cells[0] for values in cells[1:]) if cells else True
    return {
        "cell_participant_counts": {name: len(values) for name, values in sets_by_cell.items()},
        "participant_union_count": len(union),
        "participant_intersection_count": len(intersection),
        "participants_missing_some_cells": len(union - intersection),
        "same_participant_set_in_all_cells": same_set,
        "all_cells_observed": bool(cells) and all(cells),
        "participant_identifiers_included": False,
    }


def _cell_summary(observations: list[dict[str, Any]], exp: str) -> dict[str, Any]:
    by_participant: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for observation in observations:
        by_participant[observation["participant_id"]].append(observation)
    items: dict[str, Any] = {}
    for index in range(1, ITEM_COUNTS[exp] + 1):
        field = f"score_{index}"
        participant_means = [mean(row[field] for row in trials) for trials in by_participant.values()]
        counts = Counter(row[field] for row in observations)
        items[field] = {
            "participant_weighted_mean": mean(participant_means) if participant_means else None,
            "raw_ordinal_distribution": {
                "denominator": "observed_trials_for_this_item_in_this_cell",
                "denominator_n": len(observations),
                "counts": {str(value): counts[value] for value in range(1, 6)},
            },
        }
    result: dict[str, Any] = {
        "participant_count": len(by_participant),
        "trial_count": len(observations),
        "primary_item": PRIMARY[exp],
        "mean": items[PRIMARY[exp]]["participant_weighted_mean"],
        "mean_weighting": "equal_participant_weight_after_within_participant_trial_mean",
        "items": items,
    }
    if exp == "EXP_02":
        counts = Counter(row["perceived_register"] for row in observations)
        result["perceived_register_distribution"] = {
            "denominator": "observed_trials_in_this_cell",
            "denominator_n": len(observations),
            "counts": {label: counts[label] for label in REGISTERS},
        }
    return result


def analyze(
    rows: Iterable[Mapping[str, Any]],
    *,
    data_kind: str,
    protocol_id: str,
    design: str,
    include_composite: bool = False,
) -> dict[str, Any]:
    """Summarize validated observations under a declared revised protocol.

    A condition mean gives each participant equal weight after averaging that
    participant's trials. An experiment index gives each of its three condition
    means equal weight. Arithmetic means of ordinal categories are descriptive
    conventions and do not validate a measurement scale.

    The within_participant design suppresses each index unless its three cells
    contain the same nonempty participant cohort. Its optional composite also
    requires identical cohorts in all nine cells. No rows are silently dropped,
    imputed, or complete-case-filtered. Coverage is reported without raw IDs.
    """
    _choice(data_kind, DATA_KINDS, "data_kind")
    _choice(protocol_id, (PROTOCOL_ID,), "protocol_id")
    _choice(design, DESIGNS, "design")
    if not isinstance(include_composite, bool):
        raise ValidationError("include_composite", "expected a boolean")
    observations = _validated_rows(rows)
    cells: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    participants: dict[tuple[str, str], set[str]] = defaultdict(set)
    for observation in observations:
        key = (observation["experiment_id"], observation["stimulus_category"])
        cells[key].append(observation)
        participants[key].add(observation["participant_id"])

    categories: dict[str, Any] = {}
    coverage: dict[str, Any] = {}
    indices: dict[str, float | None] = {}
    index_details: dict[str, Any] = {}
    all_sets: dict[str, set[str]] = {}
    for exp, conditions in CATEGORIES.items():
        categories[exp] = {category: _cell_summary(cells[exp, category], exp) for category in conditions}
        coverage[exp] = _coverage({category: participants[exp, category] for category in conditions})
        for category in conditions:
            all_sets[f"{exp}/{category}"] = participants[exp, category]
        if not coverage[exp]["all_cells_observed"]:
            value, status = None, "SUPPRESSED_MISSING_CONDITIONS"
        elif design == "within_participant" and not coverage[exp]["same_participant_set_in_all_cells"]:
            value, status = None, "SUPPRESSED_UNMATCHED_COHORTS"
        else:
            value = mean(categories[exp][category]["mean"] for category in conditions)
            status = "UNVALIDATED_DESCRIPTIVE_INDEX"
        name = INDEX_NAMES[exp]
        indices[name] = value
        index_details[exp] = {
            "index_name": name,
            "value": value,
            "status": status,
            "primary_item": PRIMARY[exp],
            "weighting": "equal_condition_means",
            "scale_validated": False,
        }
    coverage["all_experiments"] = _coverage(all_sets)

    composite = {
        "requested": include_composite,
        "status": "NOT_REQUESTED",
        "sum": None,
        "mean": None,
        "sum_range": [3, 15],
        "mean_range": [1, 5],
        "formula": "O_test = R_index + Mn_index + Tr_index; descriptive mean = O_test / 3",
        "scale_validated": False,
    }
    if include_composite:
        global_coverage = coverage["all_experiments"]
        if not global_coverage["all_cells_observed"]:
            composite["status"] = "SUPPRESSED_MISSING_CONDITIONS"
        elif design == "within_participant" and not global_coverage["same_participant_set_in_all_cells"]:
            composite["status"] = "SUPPRESSED_UNMATCHED_COHORTS"
        else:
            values = list(indices.values())
            composite["sum"] = sum(values)
            composite["mean"] = mean(values)
            composite["status"] = (
                "UNVALIDATED_WITHIN_PARTICIPANT_DESCRIPTIVE_COMPOSITE"
                if design == "within_participant"
                else "UNVALIDATED_UNMATCHED_DESCRIPTIVE_COMPOSITE"
            )

    scientific = categories["EXP_01"]["scientific_formula"]
    random = categories["EXP_01"]["random_sequence"]
    contrast_cohorts_match = participants["EXP_01", "scientific_formula"] == participants["EXP_01", "random_sequence"]
    contrast_value = None
    if scientific["mean"] is None or random["mean"] is None:
        contrast_status = "SUPPRESSED_MISSING_CONDITIONS"
    elif design == "within_participant" and not contrast_cohorts_match:
        contrast_status = "SUPPRESSED_UNMATCHED_COHORTS"
    else:
        contrast_value = scientific["mean"] - random["mean"]
        contrast_status = "UNVALIDATED_DESCRIPTIVE_CONTRAST"

    return {
        "software_version": __version__,
        "protocol_id": protocol_id,
        "protocol_status": "REVISED_PROPOSED_PILOT_NOT_VALIDATED",
        "original_exp03_forced_choice_supported": False,
        "data_kind": data_kind,
        "design": design,
        "proof_status": "NOT_PROOF",
        "scientific_validation": False,
        "human_data_verified": False,
        "real_world_control": False,
        "author_declarations": {
            "no_overclaim": "ACTIVE",
            "article_6": {"label": "SUPREME", "status": "AUTHOR_DECLARED_UNVERIFIED_METADATA"},
        },
        "observation_count": len(observations),
        "aggregation": {
            "condition_mean": "mean of participant means; each participant has equal weight",
            "experiment_index": "mean of three condition means; each condition has equal weight",
            "raw_distribution": "counts of trials; participants with more trials contribute more raw counts",
            "ordinal_caution": "Arithmetic means treat category steps as equally spaced for description only.",
            "missing_data": "No imputation or silent row exclusion; incomplete coverage is reported.",
        },
        "categories": categories,
        "coverage": coverage,
        "indices": indices,
        "index_details": index_details,
        "composite": composite,
        "contrasts": {
            "EXP_01_scientific_formula_minus_random_sequence": {
                "value": contrast_value,
                "status": contrast_status,
                "item": "score_1",
                "unit": "rating_points",
                "same_participant_set": contrast_cohorts_match,
                "statistical_significance": "NOT_TESTED",
                "causal_interpretation": "NOT_ESTABLISHED",
            }
        },
    }


def _nonempty_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(field, "expected nonempty text")
    return value


def _normalize_formula_line(value: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", value))


def formula_overlap(sr: str, en: str, pairs: Iterable[tuple[str, str]]) -> dict[str, Any]:
    """Check complete standalone formula lines against an explicit registry.

    Normalization is NFC plus removal of whitespace within a single line. Lines
    are never joined. Superscripts, operators, and variable names are not
    rewritten. Prose/Markdown wrappers are not stripped. This is neither a
    general equation parser nor a semantic-equivalence check.
    """
    _nonempty_text(sr, "sr")
    _nonempty_text(en, "en")
    if isinstance(pairs, (str, bytes, Mapping)):
        raise ValidationError("pairs", "expected a nonempty iterable of two-string pairs")
    try:
        registry = list(pairs)
    except TypeError:
        raise ValidationError("pairs", "expected a nonempty iterable of two-string pairs") from None
    if not registry:
        raise ValidationError("pairs", "registry must not be empty")
    validated_pairs = []
    for index, pair in enumerate(registry, 1):
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValidationError(f"pairs[{index}]", "expected exactly two formula strings")
        for language, text in zip(("sr", "en"), pair):
            field = f"pairs[{index}].{language}"
            _nonempty_text(text, field)
            if any(character in FORMULA_LINE_BREAKS for character in text):
                raise ValidationError(field, "a registered formula must occupy one line")
        validated_pairs.append(pair)
    sr_lines = {_normalize_formula_line(line) for line in sr.splitlines() if line.strip()}
    en_lines = {_normalize_formula_line(line) for line in en.splitlines() if line.strip()}
    checks = []
    for sr_formula, en_formula in validated_pairs:
        in_sr = _normalize_formula_line(sr_formula) in sr_lines
        in_en = _normalize_formula_line(en_formula) in en_lines
        checks.append({
            "sr": sr_formula, "en": en_formula,
            "present_in_sr": in_sr, "present_in_en": in_en,
            "present_in_both": in_sr and in_en,
        })
    return {
        "proof_status": "NOT_PROOF",
        "metric": "LITERAL_STANDALONE_FORMULA_LINE_PRESENCE_ONLY",
        "normalization": "Unicode NFC and whitespace removal within individual lines only",
        "semantic_equivalence": "NOT_EVALUATED",
        "checks": checks,
    }


def _read_evidence_file(value: Any, field: str, *, nonempty_text: bool = False) -> tuple[Path, bytes]:
    if not isinstance(value, (str, os.PathLike)):
        raise ValidationError(field, "expected a file path")
    path = Path(value)
    if not path.is_file():
        raise ValidationError(field, "path does not identify a readable regular file")
    with path.open("rb") as handle:
        data = handle.read(MAX_EVIDENCE_BYTES + 1)
    if len(data) > MAX_EVIDENCE_BYTES:
        raise ValidationError(field, "evidence file exceeds the 10 MiB limit")
    if nonempty_text:
        try:
            decoded = data.decode("utf-8")
        except UnicodeDecodeError:
            raise ValidationError(field, "expected UTF-8 text") from None
        if not decoded.strip():
            raise ValidationError(field, "text must not be empty")
    return path, data


def _fingerprint(path: Path, data: bytes) -> dict[str, Any]:
    return {"file_name": path.name, "size_bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def _evidence_url(value: Any, field: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValidationError(field, "expected an HTTP(S) URL or None")
    try:
        parsed = urlparse(value)
        valid = parsed.scheme in ("http", "https") and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError:
        valid = False
    if not valid or value != value.strip() or any(char.isspace() for char in value):
        raise ValidationError(field, "expected an HTTP(S) URL without embedded credentials")
    return value


def review_receipt(
    provider: str,
    source_paths: Iterable[str | os.PathLike],
    prompt_path: str | os.PathLike,
    response_path: str | os.PathLike,
    *,
    scope: str,
    run_url: str | None = None,
    conversation_url: str | None = None,
) -> dict[str, Any]:
    """Hash actual supplied files; never authenticate a reviewer or its claims.

    Each input must be a regular file no larger than 10 MiB. URLs and provider
    names are supplied labels, not independently verified by
    this function. Digests prove byte identity only. A file may still contain
    an invented response; this receipt does not turn it into a genuine review.
    """
    _choice(provider, ("Kimi", "Gemini", "ChatGPT"), "provider")
    _nonempty_text(scope, "scope")
    run_url = _evidence_url(run_url, "run_url")
    conversation_url = _evidence_url(conversation_url, "conversation_url")
    if isinstance(source_paths, (str, bytes, os.PathLike, Mapping)):
        raise ValidationError("source_paths", "expected a nonempty iterable of source file paths")
    try:
        sources = list(source_paths)
    except TypeError:
        raise ValidationError("source_paths", "expected a nonempty iterable of source file paths") from None
    if not sources:
        raise ValidationError("source_paths", "at least one reviewed source file is required")
    fingerprints = []
    resolved_paths: set[Path] = set()
    for index, value in enumerate(sources, 1):
        field = f"source_paths[{index}]"
        path, data = _read_evidence_file(value, field)
        resolved = path.resolve()
        if resolved in resolved_paths:
            raise ValidationError(field, "duplicate source file path")
        resolved_paths.add(resolved)
        fingerprints.append(_fingerprint(path, data))
    prompt, prompt_data = _read_evidence_file(prompt_path, "prompt_path", nonempty_text=True)
    response, response_data = _read_evidence_file(response_path, "response_path", nonempty_text=True)
    return {
        "provider_label": provider,
        "scope": scope,
        "sources": fingerprints,
        "prompt": _fingerprint(prompt, prompt_data),
        "response": _fingerprint(response, response_data),
        "run_url_supplied": run_url,
        "conversation_url_supplied": conversation_url,
        "status": "FILE_DIGESTS_COMPUTED_ATTRIBUTION_UNVERIFIED",
        "provider_identity": "NOT_AUTHENTICATED",
        "url_contents": "NOT_VERIFIED",
        "independence": "NOT_ESTABLISHED",
        "execution_claims": "NOT_VERIFIED",
        "review_kind": "AI_ASSISTED_NOT_HUMAN_PEER_REVIEW",
        "proof_status": "NOT_PROOF",
    }


def _read_csv(path: Path) -> list[dict[str, Any]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            if not reader.fieldnames:
                raise ValidationError("input_csv", "CSV header is missing")
            if len(set(reader.fieldnames)) != len(reader.fieldnames):
                raise ValidationError("input_csv", "CSV header contains duplicate columns")
            for field in reader.fieldnames:
                if field not in ALLOWED_FIELDS:
                    raise ValidationError(field, "unsupported CSV column")
            for field in sorted(REQUIRED_COMMON_FIELDS - set(reader.fieldnames)):
                raise ValidationError(field, "required CSV column is missing")
            return list(reader)
    except UnicodeError:
        raise ValidationError("input_csv", "expected UTF-8 CSV text") from None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    analyze_parser = commands.add_parser("analyze", help="Analyze the revised pilot CSV")
    analyze_parser.add_argument("input_csv", type=Path)
    analyze_parser.add_argument("--data-kind", choices=DATA_KINDS, required=True)
    analyze_parser.add_argument("--protocol-id", choices=(PROTOCOL_ID,), required=True)
    analyze_parser.add_argument("--design", choices=DESIGNS, required=True)
    analyze_parser.add_argument("--include-composite", action="store_true")
    analyze_parser.add_argument("--output", type=Path)
    analyze_parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    if args.overwrite and args.output is None:
        parser.error("--overwrite requires --output")
    try:
        if args.output is not None:
            same_path = args.output.resolve() == args.input_csv.resolve()
            same_file = args.output.exists() and args.output.samefile(args.input_csv)
            if same_path or same_file:
                raise ValidationError("output", "output must differ from the input CSV and its file aliases")
        result = analyze(
            _read_csv(args.input_csv), data_kind=args.data_kind,
            protocol_id=args.protocol_id, design=args.design,
            include_composite=args.include_composite,
        )
        payload = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if args.output is None:
            sys.stdout.write(payload)
        else:
            mode = "w" if args.overwrite else "x"
            with args.output.open(mode, encoding="utf-8", newline="\n") as handle:
                handle.write(payload)
    except (ValidationError, OSError, csv.Error) as exc:
        parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
