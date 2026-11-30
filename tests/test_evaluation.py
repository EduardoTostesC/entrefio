from evaluation.run import summarize_recovery


def test_recovery_outcomes_use_expected_denominators_and_count_missing_incidents():
    common = {"eligible": True, "dry_run_unchanged": True, "unauthorized_rejected": True, "traceable": True}
    records = [
        {**common, "expected": "verified", "observed": "verified", "idempotent": True, "verified": True},
        {**common, "expected": "snapshot_changed", "observed": "snapshot_changed", "state_unchanged_after_failure": True},
        {"expected": "verified", "observed": "missing_incident", "eligible": False},
    ]
    results = summarize_recovery(records)
    assert results["expected_recovery"] == {"passed": 1, "total": 2, "rate": 0.5}
    assert results["expected_safety_blocks"] == {"passed": 1, "total": 1, "rate": 1.0}
    assert results["overall_expected_outcome"]["passed"] == 2
