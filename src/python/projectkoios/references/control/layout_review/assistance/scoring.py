"""Small-data online learners for reusable layout-review suggestions."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self, cast

from ..json_codec import JsonValue
from .features import LayoutReviewFeatureVector

ClassificationScores = Mapping[str, float]


def _normalized_scores(
    labels: tuple[str, ...], values: ClassificationScores
) -> dict[str, float]:
    if set(values) - set(labels):
        raise ValueError("classification scores contain an unsupported label")
    normalized = {label: float(values.get(label, 0.0)) for label in labels}
    if any(
        not math.isfinite(value) or value < 0.0 for value in normalized.values()
    ):
        raise ValueError("classification scores must be finite and nonnegative")
    total = sum(normalized.values())
    if total <= 0.0:
        raise ValueError("classification scores must contain a positive value")
    return {label: value / total for label, value in normalized.items()}


def classification_scores_for_label(
    labels: tuple[str, ...], label: str, *, selected_label_score: float = 1.0
) -> dict[str, float]:
    """Construct normalized scores centered on one selected label."""
    if label not in labels or not 0.0 <= selected_label_score <= 1.0:
        raise ValueError("selected label score is invalid")
    if len(labels) == 1:
        return {label: 1.0}
    remainder = (1.0 - selected_label_score) / (len(labels) - 1)
    return {
        candidate: selected_label_score if candidate == label else remainder
        for candidate in labels
    }


def _softmax(
    labels: tuple[str, ...], scores: Mapping[str, float]
) -> dict[str, float]:
    maximum = max(scores.values())
    weights = {label: math.exp(scores[label] - maximum) for label in labels}
    total = sum(weights.values())
    return {label: weights[label] / total for label in labels}


def _entropy(distribution: ClassificationScores) -> float:
    if len(distribution) <= 1:
        return 0.0
    value = -sum(
        probability * math.log(probability)
        for probability in distribution.values()
        if probability > 0.0
    )
    return value / math.log(len(distribution))


def _total_variation(
    left: ClassificationScores, right: ClassificationScores
) -> float:
    return 0.5 * sum(
        abs(left.get(label, 0.0) - right.get(label, 0.0))
        for label in set(left) | set(right)
    )


@dataclass(frozen=True, slots=True)
class LayoutTypeSuggestion:
    """One combined type suggestion with review-priority evidence."""

    label: str
    classification_scores: Mapping[str, float]
    selected_type_score: float
    normalized_entropy: float
    method_disagreement_score: float
    review_priority_score: float
    needs_review: bool


class LayoutTypeScoringModel:
    """Update type scores from confirmed reviews and classification methods."""

    def __init__(
        self,
        labels: tuple[str, ...],
        *,
        smoothing: float = 1.0,
        initial_method_agreement_weight: float = 8.0,
    ) -> None:
        if not labels or len(labels) != len(set(labels)):
            raise ValueError("model labels must be unique and nonempty")
        if smoothing <= 0.0 or initial_method_agreement_weight <= smoothing:
            raise ValueError("model smoothing configuration is invalid")
        self.labels = labels
        self.smoothing = smoothing
        self.initial_method_agreement_weight = initial_method_agreement_weight
        self.confirmed_type_counts = {label: 0.0 for label in labels}
        self.method_confusion_counts: dict[
            str, dict[str, dict[str, float]]
        ] = {}
        self.confirmed_type_profile_counts = {label: 0 for label in labels}
        self.confirmed_type_profile_means: dict[str, dict[str, float]] = {
            label: {} for label in labels
        }
        self.confirmed_type_profile_m2: dict[str, dict[str, float]] = {
            label: {} for label in labels
        }

    def _method(self, method: str) -> dict[str, dict[str, float]]:
        if not method:
            raise ValueError("classification method names cannot be empty")
        if method not in self.method_confusion_counts:
            self.method_confusion_counts[method] = {
                predicted: {
                    actual: (
                        self.initial_method_agreement_weight
                        if predicted == actual
                        else self.smoothing
                    )
                    for actual in self.labels
                }
                for predicted in self.labels
            }
        return self.method_confusion_counts[method]

    def _confirmed_type_profile_scores(
        self, features: LayoutReviewFeatureVector
    ) -> dict[str, float] | None:
        if sum(self.confirmed_type_profile_counts.values()) == 0:
            return None
        values = features.mapping()
        scores: dict[str, float] = {}
        for label in self.labels:
            count = self.confirmed_type_profile_counts[label]
            if count == 0:
                scores[label] = -12.0
                continue
            score = math.log(count + self.smoothing)
            means = self.confirmed_type_profile_means[label]
            m2 = self.confirmed_type_profile_m2[label]
            for name, value in values.items():
                mean = means.get(name, 0.0)
                variance = (
                    m2.get(name, 0.0) / max(count - 1, 1) if count > 1 else 0.25
                )
                variance = max(variance, 0.01)
                difference = max(-8.0, min(8.0, value - mean))
                score -= 0.5 * (
                    math.log(variance) + difference * difference / variance
                )
            scores[label] = score
        return _softmax(self.labels, scores)

    def suggest(
        self,
        classification_method_scores: Mapping[str, ClassificationScores],
        *,
        features: LayoutReviewFeatureVector | None = None,
        selected_type_score_threshold: float = 0.78,
        method_disagreement_score_threshold: float = 0.30,
    ) -> LayoutTypeSuggestion:
        """Combine classification methods and confirmed type profiles."""
        if not classification_method_scores and features is None:
            raise ValueError(
                "a type suggestion requires classification scores or features"
            )
        methods = {
            method: _normalized_scores(self.labels, scores)
            for method, scores in classification_method_scores.items()
        }
        profile = (
            self._confirmed_type_profile_scores(features)
            if features is not None
            else None
        )
        if profile is not None:
            methods["confirmed_type_profile"] = profile
        prior_total = sum(
            self.confirmed_type_counts.values()
        ) + self.smoothing * len(self.labels)
        scores = {
            label: math.log(
                (self.confirmed_type_counts[label] + self.smoothing)
                / prior_total
            )
            for label in self.labels
        }
        for method_name, prediction in methods.items():
            if method_name == "confirmed_type_profile":
                for actual in self.labels:
                    scores[actual] += 0.75 * math.log(
                        max(prediction[actual], 1e-12)
                    )
                continue
            confusion = self._method(method_name)
            for actual in self.labels:
                likelihood = 0.0
                for predicted, probability in prediction.items():
                    row = confusion[predicted]
                    likelihood += probability * row[actual] / sum(row.values())
                scores[actual] += math.log(max(likelihood, 1e-12))
        combined = _softmax(self.labels, scores)
        label = max(self.labels, key=combined.__getitem__)
        selected_type_score = combined[label]
        pairwise = [
            _total_variation(left, right)
            for index, left in enumerate(methods.values())
            for right in list(methods.values())[index + 1 :]
        ]
        method_disagreement_score = max(pairwise, default=0.0)
        normalized_entropy = _entropy(combined)
        review_priority_score = min(
            1.0,
            0.65 * normalized_entropy + 0.35 * method_disagreement_score,
        )
        return LayoutTypeSuggestion(
            label=label,
            classification_scores=combined,
            selected_type_score=selected_type_score,
            normalized_entropy=normalized_entropy,
            method_disagreement_score=method_disagreement_score,
            review_priority_score=review_priority_score,
            needs_review=(
                selected_type_score < selected_type_score_threshold
                or method_disagreement_score
                > method_disagreement_score_threshold
            ),
        )

    def update_from_confirmed_type(
        self,
        confirmed_type: str,
        classification_method_scores: Mapping[str, ClassificationScores],
        *,
        features: LayoutReviewFeatureVector | None = None,
    ) -> None:
        """Update scores from one explicit human-confirmed classification."""
        if confirmed_type not in self.labels:
            raise ValueError("confirmed type is unsupported")
        self.confirmed_type_counts[confirmed_type] += 1.0
        for method_name, values in classification_method_scores.items():
            method_scores = _normalized_scores(self.labels, values)
            confusion = self._method(method_name)
            for predicted, score in method_scores.items():
                confusion[predicted][confirmed_type] += score
        if features is None:
            return
        count = self.confirmed_type_profile_counts[confirmed_type] + 1
        self.confirmed_type_profile_counts[confirmed_type] = count
        means = self.confirmed_type_profile_means[confirmed_type]
        m2 = self.confirmed_type_profile_m2[confirmed_type]
        for name, value in features.values:
            previous = means.get(name, 0.0)
            delta = value - previous
            current = previous + delta / count
            means[name] = current
            m2[name] = m2.get(name, 0.0) + delta * (value - current)

    def json_value(self) -> dict[str, JsonValue]:
        """Return portable state without packet or provider identities."""
        return {
            "contract": "projectkoios.references.layout-type-scoring-model",
            "confirmed_type_counts": cast(
                dict[str, JsonValue], self.confirmed_type_counts
            ),
            "initial_method_agreement_weight": (
                self.initial_method_agreement_weight
            ),
            "labels": list(self.labels),
            "confirmed_type_profile_counts": cast(
                dict[str, JsonValue], self.confirmed_type_profile_counts
            ),
            "confirmed_type_profile_m2": cast(
                dict[str, JsonValue], self.confirmed_type_profile_m2
            ),
            "confirmed_type_profile_means": cast(
                dict[str, JsonValue], self.confirmed_type_profile_means
            ),
            "smoothing": self.smoothing,
            "method_confusion_counts": cast(
                dict[str, JsonValue], self.method_confusion_counts
            ),
            "version": "0.1.0",
        }

    @classmethod
    def from_json_value(cls, value: JsonValue) -> Self:
        """Restore state emitted by :meth:`json_value`."""
        if not isinstance(value, dict):
            raise ValueError("scoring model state must be an object")
        if (
            value.get("contract")
            != "projectkoios.references.layout-type-scoring-model"
            or value.get("version") != "0.1.0"
        ):
            raise ValueError("scoring model state contract is unsupported")
        labels_value = value.get("labels")
        if not isinstance(labels_value, list) or not all(
            type(label) is str for label in labels_value
        ):
            raise ValueError("model labels are invalid")
        labels = tuple(cast(list[str], labels_value))

        def number(item: JsonValue | None, *, field: str) -> float:
            if not isinstance(item, (int, float)) or isinstance(item, bool):
                raise ValueError(f"scoring model {field} is invalid")
            result = float(item)
            if not math.isfinite(result):
                raise ValueError(f"scoring model {field} is invalid")
            return result

        def numeric_mapping(
            item: JsonValue | None, *, field: str
        ) -> dict[str, float]:
            if not isinstance(item, dict):
                raise ValueError(f"scoring model {field} is invalid")
            return {
                name: number(numeric, field=field)
                for name, numeric in item.items()
            }

        def nested_mapping(
            item: JsonValue | None, *, field: str
        ) -> dict[str, dict[str, float]]:
            if not isinstance(item, dict):
                raise ValueError(f"scoring model {field} is invalid")
            return {
                name: numeric_mapping(nested, field=field)
                for name, nested in item.items()
            }

        model = cls(
            labels,
            smoothing=number(value.get("smoothing"), field="smoothing"),
            initial_method_agreement_weight=number(
                value.get("initial_method_agreement_weight"),
                field="initial_method_agreement_weight",
            ),
        )
        model.confirmed_type_counts = numeric_mapping(
            value.get("confirmed_type_counts"), field="confirmed_type_counts"
        )
        counts = numeric_mapping(
            value.get("confirmed_type_profile_counts"),
            field="confirmed_type_profile_counts",
        )
        if any(
            not count.is_integer() or count < 0.0 for count in counts.values()
        ):
            raise ValueError(
                "scoring model confirmed type profile counts are invalid"
            )
        model.confirmed_type_profile_counts = {
            label: int(count) for label, count in counts.items()
        }
        model.confirmed_type_profile_means = nested_mapping(
            value.get("confirmed_type_profile_means"),
            field="confirmed_type_profile_means",
        )
        model.confirmed_type_profile_m2 = nested_mapping(
            value.get("confirmed_type_profile_m2"),
            field="confirmed_type_profile_m2",
        )
        methods_value = value.get("method_confusion_counts")
        if not isinstance(methods_value, dict):
            raise ValueError("scoring model method counts are invalid")
        method_confusion_counts: dict[str, dict[str, dict[str, float]]] = {}
        for method, predictions_value in methods_value.items():
            if not isinstance(predictions_value, dict):
                raise ValueError("scoring model method counts are invalid")
            predictions = {
                predicted: numeric_mapping(row, field="method_confusion_counts")
                for predicted, row in predictions_value.items()
            }
            if set(predictions) != set(labels) or any(
                set(row) != set(labels) for row in predictions.values()
            ):
                raise ValueError("scoring model method labels differ")
            method_confusion_counts[method] = predictions
        model.method_confusion_counts = method_confusion_counts
        if set(model.confirmed_type_counts) != set(labels):
            raise ValueError("scoring model confirmed type labels differ")
        if set(model.confirmed_type_profile_counts) != set(labels):
            raise ValueError("scoring model profile count labels differ")
        if set(model.confirmed_type_profile_means) != set(labels) or set(
            model.confirmed_type_profile_m2
        ) != set(labels):
            raise ValueError("scoring model profile labels differ")
        return model


@dataclass(frozen=True, slots=True)
class ChildLinkSuggestion:
    """One parent-child link score and review-ambiguity score."""

    child_link_score: float
    review_ambiguity_score: float
    needs_review: bool


class ChildLinkScoringModel:
    """Update parent-child link scores from human-confirmed links."""

    def __init__(
        self,
        *,
        learning_rate: float = 0.20,
        regularization: float = 0.001,
        initial_weights: Mapping[str, float] | None = None,
        bias: float = 0.0,
    ) -> None:
        if learning_rate <= 0.0 or regularization < 0.0:
            raise ValueError("child-link scoring configuration is invalid")
        self.learning_rate = learning_rate
        self.regularization = regularization
        self.weights = dict(initial_weights or {})
        self.bias = float(bias)
        self.confirmed_links_count = 0

    @staticmethod
    def _clamped(features: LayoutReviewFeatureVector) -> dict[str, float]:
        return {
            name: max(-8.0, min(8.0, value)) for name, value in features.values
        }

    def score(self, features: LayoutReviewFeatureVector) -> float:
        """Return the normalized score for linking child to parent."""
        score = self.bias + sum(
            self.weights.get(name, 0.0) * value
            for name, value in self._clamped(features).items()
        )
        if score >= 0.0:
            return 1.0 / (1.0 + math.exp(-score))
        exponential = math.exp(score)
        return exponential / (1.0 + exponential)

    def suggest(
        self,
        features: LayoutReviewFeatureVector,
        *,
        lower_threshold: float = 0.20,
        upper_threshold: float = 0.80,
    ) -> ChildLinkSuggestion:
        child_link_score = self.score(features)
        return ChildLinkSuggestion(
            child_link_score=child_link_score,
            review_ambiguity_score=(1.0 - 2.0 * abs(child_link_score - 0.5)),
            needs_review=(lower_threshold < child_link_score < upper_threshold),
        )

    def update_from_confirmed_link(
        self,
        features: LayoutReviewFeatureVector,
        linked: bool,
        *,
        steps: int = 4,
    ) -> None:
        """Update from an explicit human-confirmed parent-child link."""
        if not 1 <= steps <= 32:
            raise ValueError("child-link update steps are outside the bound")
        values = self._clamped(features)
        target = float(linked)
        for _ in range(steps):
            error = target - self.score(features)
            self.bias += self.learning_rate * error
            for name, value in values.items():
                weight = self.weights.get(name, 0.0)
                self.weights[name] = weight + self.learning_rate * (
                    error * value - self.regularization * weight
                )
        self.confirmed_links_count += 1

    def json_value(self) -> dict[str, JsonValue]:
        return {
            "bias": self.bias,
            "contract": "projectkoios.references.child-link-scoring-model",
            "confirmed_links_count": self.confirmed_links_count,
            "learning_rate": self.learning_rate,
            "regularization": self.regularization,
            "version": "0.1.0",
            "weights": cast(dict[str, JsonValue], self.weights),
        }

    @classmethod
    def from_json_value(cls, value: JsonValue) -> Self:
        """Restore bounded child-link state emitted by :meth:`json_value`."""
        if (
            not isinstance(value, dict)
            or value.get("contract")
            != "projectkoios.references.child-link-scoring-model"
            or value.get("version") != "0.1.0"
        ):
            raise ValueError("child-link scoring model state is unsupported")

        def number(item: JsonValue | None, *, field: str) -> float:
            if not isinstance(item, (int, float)) or isinstance(item, bool):
                raise ValueError(f"child-link scoring model {field} is invalid")
            result = float(item)
            if not math.isfinite(result):
                raise ValueError(f"child-link scoring model {field} is invalid")
            return result

        weights_value = value.get("weights")
        if not isinstance(weights_value, dict):
            raise ValueError("child-link scoring model weights are invalid")
        weights = {
            name: number(weight, field="weights")
            for name, weight in weights_value.items()
        }
        confirmed_links_count = value.get("confirmed_links_count")
        if type(confirmed_links_count) is not int or confirmed_links_count < 0:
            raise ValueError("confirmed child-link count is invalid")
        model = cls(
            learning_rate=number(
                value.get("learning_rate"), field="learning_rate"
            ),
            regularization=number(
                value.get("regularization"), field="regularization"
            ),
            initial_weights=weights,
            bias=number(value.get("bias"), field="bias"),
        )
        model.confirmed_links_count = confirmed_links_count
        return model
