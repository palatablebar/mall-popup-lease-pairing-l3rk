from math import log2
import pytest
from leasehub.cases import load_case
from leasehub.tenant_handover.service import measure
from leasehub.workflow import run_case


def test_unknown_relevance_is_reported():
    # TRAP-43
    stats = measure(["not-relevant"], {"not-relevant": 0}, 3)
    assert stats.status == "NO_RELEVANT_JUDGMENTS"
    assert stats.ndcg is None and stats.recall is None and stats.assessed == 1


def test_review_baseline_matches_independent_calculation():
    stats = measure(["b", "a"], {"a": 3, "b": 1, "c": 0}, 2)
    expected = (1 + 7 / log2(3)) / (7 + 1 / log2(3))
    assert stats.ndcg == pytest.approx(expected, abs=1e-6)
    assert stats.precision == 1 and stats.recall == 1


def test_deduplicates_ranked_ids_before_scoring():
    assert measure(["a", "a", "b"], {"a": 3, "b": 2}, 2) == measure(
        ["a", "b"], {"a": 3, "b": 2}, 2
    )


def test_rejects_values_outside_rating_range():
    with pytest.raises(ValueError, match="等级"):
        measure(["a"], {"a": 4}, 2)


def test_replay_funnel_counts_are_conserved():
    report = run_case(load_case("baseline"))["stages"][-1]["metrics"]
    assert (
        report["可见材料"]
        >= report["已召回"]
        >= report["已获准"]
        >= report["已入选"]
        >= 2
    )
    assert "目录/BAD_RECORD/measures" in report["原因统计"]


def test_dispatch_value_against_operator_reference():
    request = load_case("baseline")
    request["request"]["limit"] = 20
    replay = run_case(request)
    matched = next(
        record for record in replay["recommendations"] if record["id"] == "K11"
    )
    assert matched["交接测算"]["实付日租"] == 3280
    assert replay["stages"][-1]["metrics"]["交接测算汇总"]
