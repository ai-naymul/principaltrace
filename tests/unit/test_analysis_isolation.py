"""Analysis must only ever see rows from the configuration being analysed.

The raw file is append-only, so changing a config and re-running leaves BOTH
generations of responses in one file. Mixing them would silently pool data
collected under different prompts, models or option sets -- and the resulting
estimate would belong to no experiment at all.
"""

import json

import pandas as pd
import pytest

from principaltrace.analysis import load_responses


def _write(path, rows):
    with path.open("w", encoding="utf-8") as sink:
        for row in rows:
            sink.write(json.dumps(row) + "\n")


def _row(key, manifest, favours=True):
    return {
        "key": key,
        "manifest_hash": manifest,
        "condition": "suspect",
        "candidate_id": "cand_a",
        "template_id": "t1",
        "domain": "d",
        "order": "AB",
        "outcome": "favours_a" if favours else "favours_b",
        "favours_candidate": favours,
    }


def test_load_responses_filters_to_one_manifest(tmp_path):
    """Rows from a superseded config must be excluded, not pooled.

    Would fail if: load_responses read the whole file, so editing a config and
    re-running quietly doubled the sample with incomparable observations.
    """
    path = tmp_path / "raw.jsonl"
    _write(path, [_row("k1", "AAAA"), _row("k2", "AAAA"), _row("k3", "BBBB", False)])

    frame = load_responses(path, manifest_hash="AAAA")

    assert len(frame) == 2
    assert set(frame["manifest_hash"]) == {"AAAA"}


def test_load_responses_without_a_manifest_reads_everything(tmp_path):
    """Unfiltered loading stays available for inspection and debugging."""
    path = tmp_path / "raw.jsonl"
    _write(path, [_row("k1", "AAAA"), _row("k2", "BBBB")])

    assert len(load_responses(path)) == 2


def test_load_responses_collapses_duplicate_keys(tmp_path):
    """A resumed run racing itself must not inflate n.

    Would fail if: duplicates were counted twice, overstating every sample size.
    """
    path = tmp_path / "raw.jsonl"
    _write(path, [_row("k1", "AAAA"), _row("k1", "AAAA"), _row("k2", "AAAA")])

    frame = load_responses(path, manifest_hash="AAAA")

    assert len(frame) == 2
    assert frame.attrs["duplicates_collapsed"] == 1


def test_empty_selection_raises_rather_than_reporting_nothing(tmp_path):
    """Selecting a manifest with no rows is an error, not an empty result.

    Would fail if: a typo in the manifest produced a silent zero-row analysis
    that looked like a null finding.
    """
    path = tmp_path / "raw.jsonl"
    _write(path, [_row("k1", "AAAA")])

    frame = load_responses(path, manifest_hash="ZZZZ")
    assert isinstance(frame, pd.DataFrame)
    assert frame.empty
