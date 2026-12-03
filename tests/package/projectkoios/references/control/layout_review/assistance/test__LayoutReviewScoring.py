from __future__ import annotations

from projectkoios.references.control.layout_review.assistance import (
    ChildLinkScoringModel,
    LayoutReviewFeatureVector,
    LayoutReviewScoringModel,
    LayoutTypeScoringModel,
    block_feature_vector,
    classification_scores_for_label,
    geometry_classification_scores,
    pair_feature_vector,
    preserve_source_equation_number,
    review_units,
)
from projectkoios.references.control.layout_review.packet import (
    LayoutReviewBlock,
    LayoutReviewImage,
    LayoutReviewPage,
)


def _block(
    block_id: str,
    order: int,
    box: tuple[float, float, float, float],
    text: str,
) -> LayoutReviewBlock:
    return LayoutReviewBlock(
        block_id=block_id,
        order_index=order,
        bounding_box_pixels=box,
        block_type="text",
        text=text,
        ambiguity_evidence=(),
        overlaps=(),
    )


def _page() -> LayoutReviewPage:
    blocks = (
        _block(
            "block:header", 0, (180.0, 20.0, 820.0, 45.0), "ARTICLE TITLE 7"
        ),
        _block(
            "block:paragraph",
            1,
            (100.0, 100.0, 900.0, 190.0),
            "We consider a smooth function and prove the following estimate.",
        ),
        _block(
            "block:equation", 2, (300.0, 210.0, 700.0, 270.0), "∫ |∇u|² ≤ κ"
        ),
        _block("block:glyph", 3, (450.0, 220.0, 470.0, 245.0), "τ"),
    )
    return LayoutReviewPage(
        page_id="page:opaque",
        result_id="result:opaque",
        page_index=0,
        image=LayoutReviewImage(
            relative_path="page.png",
            sha256="0" * 64,
            byte_size=1,
            media_type="image/png",
            width=1000,
            height=1400,
        ),
        ambiguity_evidence=(),
        warnings=(),
        blocks=blocks,
    )


def test_geometry_scores_does_not_default_every_block_to_text() -> None:
    page = _page()
    score_sets = [
        geometry_classification_scores(page, block) for block in page.blocks
    ]

    assert max(score_sets[0], key=score_sets[0].__getitem__) == "header"
    assert max(score_sets[1], key=score_sets[1].__getitem__) == "paragraph"
    assert max(score_sets[2], key=score_sets[2].__getitem__) == "equation"


def test_review_units_reduces_fragments_and_partitions_ids() -> None:
    page = _page()
    units = review_units(page)
    unit_block_ids = [
        block_id for unit in units for block_id in unit.block_ids()
    ]
    equation_unit = next(
        unit for unit in units if unit.suggested_type == "equation"
    )

    assert set(unit_block_ids) == set(page.block_ids())
    assert len(unit_block_ids) == len(set(unit_block_ids))
    assert "block:glyph" in equation_unit.child_block_ids
    assert len(units) < len(page.blocks)


def test_fragment_combination_preserves_source_backed_equation_number() -> None:
    page = _page()
    numbered = _block(
        "block:numbered",
        4,
        (300.0, 300.0, 700.0, 350.0),
        "L2(B1). (8)",
    )
    markdown = preserve_source_equation_number(
        "$$x \\leq y$$", (page.blocks[2], numbered)
    )

    assert markdown == "$$x \\leq y \\tag{8}\n$$"


def test_method_reliability_learns_from_human_disagreement() -> None:
    labels = ("paragraph", "equation")
    model = LayoutTypeScoringModel(labels)
    method_scores = {
        "geometry": classification_scores_for_label(
            labels, "paragraph", selected_label_score=0.95
        ),
        "ollama:qwen": classification_scores_for_label(
            labels, "equation", selected_label_score=0.95
        ),
    }
    before = model.suggest(method_scores)
    for _ in range(12):
        model.update_from_confirmed_type("equation", method_scores)
    after = model.suggest(method_scores)

    assert before.needs_review
    assert after.label == "equation"
    assert after.selected_type_score > before.selected_type_score
    assert after.selected_type_score > 0.85


def test_confirmed_type_profiles_adapt_to_human_labels() -> None:
    labels = ("paragraph", "equation")
    model = LayoutTypeScoringModel(labels)
    paragraph = LayoutReviewFeatureVector.from_mapping(
        {"width": 0.8, "math": 0.0}
    )
    equation = LayoutReviewFeatureVector.from_mapping(
        {"width": 0.4, "math": 0.8}
    )
    starting_scores = {"geometry": {"paragraph": 0.5, "equation": 0.5}}
    for _ in range(4):
        model.update_from_confirmed_type(
            "paragraph", starting_scores, features=paragraph
        )
        model.update_from_confirmed_type(
            "equation", starting_scores, features=equation
        )

    suggestion = model.suggest(starting_scores, features=equation)
    assert suggestion.label == "equation"
    assert suggestion.classification_scores["equation"] > 0.9


def test_type_model_state_round_trips() -> None:
    labels = ("paragraph", "equation")
    model = LayoutTypeScoringModel(labels)
    method_scores = {
        "geometry": classification_scores_for_label(
            labels, "paragraph", selected_label_score=0.7
        ),
        "ollama:qwen": classification_scores_for_label(
            labels, "equation", selected_label_score=0.9
        ),
    }
    features = LayoutReviewFeatureVector.from_mapping(
        {"width": 0.4, "math": 0.8}
    )
    model.update_from_confirmed_type(
        "equation", method_scores, features=features
    )
    restored = LayoutTypeScoringModel.from_json_value(model.json_value())

    assert (
        restored.suggest(method_scores, features=features).classification_scores
        == model.suggest(method_scores, features=features).classification_scores
    )


def test_child_link_model_updates_score() -> None:
    page = _page()
    parent = page.blocks[2]
    child = page.blocks[3]
    features = pair_feature_vector(
        page, parent, child, suggested_child_link_score=0.9
    )
    model = ChildLinkScoringModel()
    before = model.score(features)
    for _ in range(8):
        model.update_from_confirmed_link(features, True)
    after = model.score(features)

    assert after > before
    assert after > 0.8


def test_review_scoring_model_combines_geometry_qwen_and_feedback() -> None:
    page = _page()
    paragraph = page.blocks[1]
    labels = ("text", "header", "paragraph", "equation", "footnote")
    model = LayoutReviewScoringModel.with_default_parameters(labels)
    ollama_scores = {
        "ollama:qwen3.5:9b": classification_scores_for_label(
            labels, "equation", selected_label_score=0.8
        )
    }
    initial = model.suggest_type(
        page, paragraph, classification_method_scores=ollama_scores
    )
    model.update_from_confirmed_type(
        page,
        paragraph,
        "paragraph",
        classification_method_scores=ollama_scores,
    )
    updated = model.suggest_type(
        page, paragraph, classification_method_scores=ollama_scores
    )
    restored = LayoutReviewScoringModel.from_json_value(model.json_value())

    assert block_feature_vector(page, paragraph).mapping()
    assert (
        updated.classification_scores["paragraph"]
        > initial.classification_scores["paragraph"]
    )
    assert (
        restored.suggest_type(
            page, paragraph, classification_method_scores=ollama_scores
        ).classification_scores
        == updated.classification_scores
    )
