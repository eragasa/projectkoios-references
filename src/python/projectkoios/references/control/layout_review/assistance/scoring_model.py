"""Reusable scoring model updated only by human-confirmed review feedback."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self

from ..json_codec import JsonValue
from ..packet import LayoutReviewBlock, LayoutReviewPage
from .features import block_feature_vector, pair_feature_vector
from .heuristics import (
    default_child_link_model,
    geometry_classification_scores,
)
from .scoring import (
    ChildLinkScoringModel,
    ChildLinkSuggestion,
    ClassificationScores,
    LayoutTypeScoringModel,
    LayoutTypeSuggestion,
)


@dataclass(slots=True)
class LayoutReviewScoringModel:
    """Document-independent scores reusable across private review packets."""

    type_model: LayoutTypeScoringModel
    child_link_model: ChildLinkScoringModel

    @classmethod
    def with_default_parameters(
        cls, labels: tuple[str, ...]
    ) -> LayoutReviewScoringModel:
        """Create default geometry-based scores without review feedback."""
        return cls(
            type_model=LayoutTypeScoringModel(labels),
            child_link_model=default_child_link_model(),
        )

    def classification_scores_by_method(
        self,
        page: LayoutReviewPage,
        block: LayoutReviewBlock,
        *,
        classification_method_scores: Mapping[str, ClassificationScores]
        | None = None,
    ) -> dict[str, ClassificationScores]:
        """Combine geometry scores with other classification methods."""
        geometry = geometry_classification_scores(page, block)
        return {
            "geometry": {
                label: geometry.get(label, 0.0)
                for label in self.type_model.labels
            },
            **dict(classification_method_scores or {}),
        }

    def suggest_type(
        self,
        page: LayoutReviewPage,
        block: LayoutReviewBlock,
        *,
        classification_method_scores: Mapping[str, ClassificationScores]
        | None = None,
    ) -> LayoutTypeSuggestion:
        """Rank one type and whether it still needs explicit human review."""
        return self.type_model.suggest(
            self.classification_scores_by_method(
                page,
                block,
                classification_method_scores=classification_method_scores,
            ),
            features=block_feature_vector(page, block),
        )

    def update_from_confirmed_type(
        self,
        page: LayoutReviewPage,
        block: LayoutReviewBlock,
        confirmed_type: str,
        *,
        classification_method_scores: Mapping[str, ClassificationScores]
        | None = None,
    ) -> None:
        """Update from a confirmed classification without reminting IDs."""
        self.type_model.update_from_confirmed_type(
            confirmed_type,
            self.classification_scores_by_method(
                page,
                block,
                classification_method_scores=classification_method_scores,
            ),
            features=block_feature_vector(page, block),
        )

    def suggest_child_link(
        self,
        page: LayoutReviewPage,
        parent: LayoutReviewBlock,
        child: LayoutReviewBlock,
        *,
        suggested_child_link_score: float = 0.5,
    ) -> ChildLinkSuggestion:
        """Score one bounded existing-ID parent-child link."""
        return self.child_link_model.suggest(
            pair_feature_vector(
                page,
                parent,
                child,
                suggested_child_link_score=suggested_child_link_score,
            )
        )

    def update_from_confirmed_child_link(
        self,
        page: LayoutReviewPage,
        parent: LayoutReviewBlock,
        child: LayoutReviewBlock,
        linked: bool,
        *,
        suggested_child_link_score: float = 0.5,
    ) -> None:
        """Update from an explicit confirmed or rejected child link."""
        self.child_link_model.update_from_confirmed_link(
            pair_feature_vector(
                page,
                parent,
                child,
                suggested_child_link_score=suggested_child_link_score,
            ),
            linked,
        )

    def json_value(self) -> dict[str, JsonValue]:
        """Return provider-neutral reusable state for private persistence."""
        return {
            "child_link_model": self.child_link_model.json_value(),
            "contract": "projectkoios.references.layout-review-scoring-model",
            "type_model": self.type_model.json_value(),
            "version": "0.1.0",
        }

    @classmethod
    def from_json_value(cls, value: JsonValue) -> Self:
        """Restore state emitted by :meth:`json_value`."""
        if (
            not isinstance(value, dict)
            or value.get("contract")
            != "projectkoios.references.layout-review-scoring-model"
            or value.get("version") != "0.1.0"
        ):
            raise ValueError("layout-review scoring state is unsupported")
        return cls(
            type_model=LayoutTypeScoringModel.from_json_value(
                value.get("type_model")
            ),
            child_link_model=ChildLinkScoringModel.from_json_value(
                value.get("child_link_model")
            ),
        )
