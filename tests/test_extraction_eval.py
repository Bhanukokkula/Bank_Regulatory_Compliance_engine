from covenant.eval.extraction_eval import _span_iou, match_obligations, normalize_actor
from covenant.schemas import Citation, Obligation


def make_ob(id_, section, start, end, **overrides):
    defaults = dict(
        id=id_,
        citation=Citation(source="31 CFR", section=section, char_start=start, char_end=end),
        verbatim_text="x" * (end - start),
        actor="the bank",
        modality="mandatory",
        action="do something",
        obligation_type="program",
        normalized_statement="stmt",
    )
    defaults.update(overrides)
    return Obligation(**defaults)


def test_span_iou_identical_spans_is_one():
    assert _span_iou((0, 10), (0, 10)) == 1.0


def test_span_iou_disjoint_spans_is_zero():
    assert _span_iou((0, 10), (20, 30)) == 0.0


def test_span_iou_partial_overlap():
    # intersection 5 (5..10), union 15 (0..15)
    assert _span_iou((0, 10), (5, 15)) == 5 / 15


def test_match_obligations_perfect_match():
    gold = [make_ob("G1", "1.1", 0, 10)]
    predicted = [make_ob("P1", "1.1", 0, 10)]
    result = match_obligations(gold, predicted)
    assert len(result.matched) == 1
    assert result.precision == 1.0
    assert result.recall == 1.0
    assert result.f1 == 1.0


def test_match_obligations_missed_gold_is_false_negative():
    gold = [make_ob("G1", "1.1", 0, 10), make_ob("G2", "1.1", 20, 30)]
    predicted = [make_ob("P1", "1.1", 0, 10)]
    result = match_obligations(gold, predicted)
    assert len(result.matched) == 1
    assert len(result.unmatched_gold) == 1
    assert result.unmatched_gold[0].id == "G2"
    assert result.recall == 0.5
    assert result.precision == 1.0


def test_match_obligations_extra_predicted_is_false_positive():
    gold = [make_ob("G1", "1.1", 0, 10)]
    predicted = [make_ob("P1", "1.1", 0, 10), make_ob("P2", "1.1", 50, 60)]
    result = match_obligations(gold, predicted)
    assert len(result.matched) == 1
    assert len(result.unmatched_predicted) == 1
    assert result.precision == 0.5
    assert result.recall == 1.0


def test_match_obligations_below_iou_threshold_does_not_match():
    gold = [make_ob("G1", "1.1", 0, 10)]
    predicted = [make_ob("P1", "1.1", 0, 3)]  # IoU = 3/10 = 0.3 < 0.5 threshold
    result = match_obligations(gold, predicted)
    assert len(result.matched) == 0
    assert len(result.unmatched_gold) == 1
    assert len(result.unmatched_predicted) == 1


def test_match_obligations_different_sections_never_match():
    gold = [make_ob("G1", "1.1", 0, 10)]
    predicted = [make_ob("P1", "2.2", 0, 10)]  # identical span, different section
    result = match_obligations(gold, predicted)
    assert len(result.matched) == 0


def test_match_obligations_greedy_prefers_highest_iou():
    gold = [make_ob("G1", "1.1", 0, 10)]
    predicted = [
        make_ob("P1", "1.1", 0, 12),  # IoU = 10/12
        make_ob("P1b", "1.1", 0, 10),  # IoU = 1.0, should win
    ]
    result = match_obligations(gold, predicted)
    assert len(result.matched) == 1
    assert result.matched[0].predicted.id == "P1b"


def test_field_accuracy_on_matched_pairs():
    gold = [make_ob("G1", "1.1", 0, 10, modality="mandatory", actor="the bank")]
    predicted = [make_ob("P1", "1.1", 0, 10, modality="permitted", actor="The Bank")]
    result = match_obligations(gold, predicted)
    assert result.field_accuracy("modality") == 0.0  # mismatch
    assert result.field_accuracy("actor") == 1.0  # case-insensitive match


def test_run_extraction_eval_end_to_end_against_real_gold_and_db():
    from covenant.eval import run_extraction_eval

    result = run_extraction_eval()
    assert result["gold_count"] > 0
    assert result["predicted_count"] > 0
    for metric in result["metrics"].values():
        assert metric["result"] is not None
        assert 0.0 <= metric["result"] <= 1.0


def test_normalize_actor_groups_bank_phrasings_together():
    assert normalize_actor("the bank") == normalize_actor("A bank")
    assert normalize_actor("the bank") == normalize_actor("Every bank")
    assert normalize_actor("the bank") == normalize_actor(
        "a bank, or any director, officer, employee, or agent of any bank"
    )


def test_normalize_actor_does_not_let_regulator_mention_override_bank_actor():
    # "A bank regulated by a Federal functional regulator" names the bank as the
    # actor - the regulator is only a modifier. A naive substring check that
    # matches "federal functional regulator" before "bank" gets this backwards.
    assert normalize_actor("A bank regulated by a Federal functional regulator") == "bank"
    assert normalize_actor("A bank lacking a Federal functional regulator") == "bank"


def test_normalize_actor_does_not_paper_over_non_actor_errors():
    # "The CIP" and "the record" are not real actors - the bank is. These must
    # NOT be normalized into the "bank" bucket; they are genuine extraction
    # errors and should keep scoring as wrong.
    assert normalize_actor("The CIP") != normalize_actor("the bank")
    assert normalize_actor("the record") != normalize_actor("the bank")
    assert normalize_actor("The CIP") == normalize_actor("the CIP")  # but consistent with itself


def test_normalize_actor_distinguishes_institution_roles():
    assert normalize_actor("the transmittor's financial institution") != normalize_actor(
        "the recipient's financial institution"
    )
    assert normalize_actor("a transmittor's financial institution") == normalize_actor(
        "the transmittor's financial institution"
    )
