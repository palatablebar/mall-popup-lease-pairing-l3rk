from copy import deepcopy
import pytest
from leasehub.cases import load_case
from leasehub.pop_brief.service import (
    annotate_pop_brief,
    parse_pop_brief,
    explain_pop_brief,
)


def test_fullwidth_offsets():
    # TRAP-45
    request = parse_pop_brief({"query": "🙂ＡＢＣ Cafe\u0301 我们一起"})
    report = annotate_pop_brief(request)
    assert report[0]["term"] == "abc"
    assert report[0]["span"] == [1, 4] and report[0]["source"] == "ＡＢＣ"
    assert report[1]["term"] == "café" and report[1]["source"] == "Cafe\u0301"


def test_same_term_only_occupies_one_slot():
    request = parse_pop_brief({"query": "一个 一个 Ｂ b"})
    assert [term.key for term in request.terms if not term.derived] == ["一个", "b"]


def test_unrecognized_options_are_rejected():
    with pytest.raises(ValueError, match="未识别字段"):
        parse_pop_brief({"query": "预演", "retired": False})


def test_window_cannot_start_before_replay():
    with pytest.raises(ValueError, match="工作窗"):
        parse_pop_brief({"query": "预演", "as_of": 9, "window": [8, 16]})


def test_request_retains_mandatory_and_custom_permits():
    request = parse_pop_brief({"query": "补录", "essentials": ["工程复核", "工程复核"]})
    assert request.essentials == ("给排水", "工程复核")
    assert len(explain_pop_brief(request)["业务限制"]) == 3


def test_absolute_limit_rejects_booleans():
    sample = deepcopy(load_case("baseline")["request"])
    sample["limit"] = True
    with pytest.raises(ValueError, match="推荐上限"):
        parse_pop_brief(sample)
