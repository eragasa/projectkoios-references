"""Derive a semantic transcript from bounded textbook TOC evidence."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.source_reference import SourceReference
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript
from projectkoios.ingestion.identity import stable_id

_DERIVATION_CONTRACT_VERSION = "1.0"
_DERIVATION_IMPLEMENTATION_NAME = (
    "projectkoios-textbook-table-of-contents-transcript-derivation"
)
_DERIVATION_IMPLEMENTATION_VERSION = "1.0.5"
_MAX_TOC_PARAGRAPHS = 2_048
_MAX_UNITS = 32
_MAX_CHAPTERS = 256
_MAX_SECTIONS_PER_CHAPTER = 256

_UNIT = re.compile(r"^UNIT\s+([IVXLC0-9]+)\s+(.+)$", re.IGNORECASE)
_TOC_CLOSING_PAGE_LABEL = re.compile(r"\d{1,6}")
_CHAPTER = re.compile(
    r"^(\*|[“\"])?\s*Chapter\s+(\d{1,3})\s+(.+)$",
    re.IGNORECASE,
)
_CHAPTER_LIKE = re.compile(
    r"^.*Chapter\s+\d{1,3}\s+.+$",
    re.IGNORECASE,
)
_APPENDIX = re.compile(r"^Appendix\s+([A-Z0-9]+)\s+(.+)$", re.IGNORECASE)
_SECTION = re.compile(
    r"^(\*|[“\"]|†|†\*|\*†|t|f|\$|j-|:\*)?"
    r"([0-9lI]{1,3}\.[0-9]{1,3})(?:\s+(.*))?$"
)
_SECTION_LIKE = re.compile(
    r"^.*[0-9lI]{1,3}\.[0-9]{1,3}(?:\s+.*)?$"
)
_NUMERIC_ONLY = re.compile(r"^[0-9\s]+$")
_ROMAN_ONLY = re.compile(r"^[IVXLCDM]+$", re.IGNORECASE)
_CONNECTOR = re.compile(
    r"(?:\band|\bor|\bof|\bthe|\bin|\bwith|\bfor|\bto)$",
    re.IGNORECASE,
)


class TableOfContentsTranscriptDerivationError(ValueError):
    """Raised when a bounded TOC transcript cannot be derived exactly."""


@dataclass(frozen=True, slots=True)
class _EvidenceText:
    text: str
    references: tuple[SourceReference, ...]


@dataclass(frozen=True, slots=True)
class _SectionCandidate:
    label: str
    title: str
    marked_optional: bool
    marked_advanced: bool
    references: tuple[SourceReference, ...]


@dataclass(frozen=True, slots=True)
class _ChapterCandidate:
    number: int
    title: str
    marked_optional: bool
    references: tuple[SourceReference, ...]
    body: tuple[_EvidenceText, ...]


@dataclass(frozen=True, slots=True)
class _UnitCandidate:
    label: str
    title: str
    references: tuple[SourceReference, ...]
    chapters: tuple[_ChapterCandidate, ...]


def _unique_references(
    *inventories: tuple[SourceReference, ...],
) -> tuple[SourceReference, ...]:
    result: list[SourceReference] = []
    observed: set[tuple[str, str]] = set()
    for inventory in inventories:
        for reference in inventory:
            key = (reference.source_identity, reference.span_id)
            if key not in observed:
                observed.add(key)
                result.append(reference)
    return tuple(result)


def _paragraph_text(block: Paragraph) -> tuple[str, bool]:
    values: list[str] = []
    supported = True
    for item in block.content:
        if type(item) is Text:
            values.append(item.value)
        else:
            supported = False
    return "\n".join(values).strip(), supported


def _toc_evidence(transcript: SemanticTranscript) -> tuple[_EvidenceText, ...]:
    result: list[_EvidenceText] = []
    started = False
    terminated = False
    for section in transcript.sections:
        for block in section.content:
            if not started:
                if type(block) is not Paragraph:
                    continue
                candidate, supported = _paragraph_text(block)
                if candidate.upper() != "CONTENTS":
                    continue
                if not supported:
                    raise TableOfContentsTranscriptDerivationError(
                        "table-of-contents paragraph contains unsupported "
                        "inline content"
                    )
                started = True
            if type(block) is not Paragraph:
                raise TableOfContentsTranscriptDerivationError(
                    "table-of-contents evidence contains an unsupported block"
                )
            text, supported = _paragraph_text(block)
            if not supported:
                raise TableOfContentsTranscriptDerivationError(
                    "table-of-contents paragraph contains unsupported inline "
                    "content"
                )
            if not text:
                continue
            segments = _segments(text)
            index_positions = tuple(
                index
                for index, segment in enumerate(segments)
                if segment.lower() == "index"
            )
            if index_positions:
                if (
                    index_positions != (0,)
                    or len(segments) > 2
                    or any(
                        _TOC_CLOSING_PAGE_LABEL.fullmatch(segment) is None
                        for segment in segments[1:]
                    )
                ):
                    raise TableOfContentsTranscriptDerivationError(
                        "table-of-contents closing boundary must be an Index "
                        "segment followed by at most one numeric page locator"
                    )
                text = "Index"
                terminated = True
            result.append(
                _EvidenceText(
                    text=text,
                    references=block.source_references,
                )
            )
            if len(result) > _MAX_TOC_PARAGRAPHS:
                raise TableOfContentsTranscriptDerivationError(
                    "table-of-contents evidence exceeds its bounded inventory"
                )
            if terminated:
                break
        if terminated:
            break
    if not started:
        raise TableOfContentsTranscriptDerivationError(
            "semantic transcript has no exact table-of-contents boundary"
        )
    if not terminated:
        raise TableOfContentsTranscriptDerivationError(
            "table-of-contents evidence has no supported closing boundary"
        )
    return tuple(result)


def _normalize_unit_label(value: str) -> str:
    return value.upper().replace("1", "I").replace("0", "O")


def _segments(value: str) -> tuple[str, ...]:
    return tuple(line.strip() for line in value.splitlines() if line.strip())


def _section_match(value: str) -> tuple[str, str, bool, bool] | None:
    match = _SECTION.fullmatch(value.strip())
    if match is None:
        return None
    marker, raw_label, title = match.groups()
    label = raw_label.replace("l", "1").replace("I", "1")
    marker = marker or ""
    marked_optional = marker in {"*", "“", '"', "†*", "*†", ":*"}
    marked_advanced = marker in {"†", "†*", "*†", "t", "f", "$", "j-"}
    return label, (title or "").strip(), marked_optional, marked_advanced


def _is_noise(value: str) -> bool:
    normalized = value.strip()
    upper = normalized.upper()
    return (
        not normalized
        or _NUMERIC_ONLY.fullmatch(normalized) is not None
        or _ROMAN_ONLY.fullmatch(normalized) is not None
        or "CONTENTS" in upper
        or upper.startswith("*DENOTES ")
        or upper.startswith("T DENOTES ")
    )


def _merge_title_fragments(
    fragments: list[_EvidenceText],
    *,
    expected: int,
) -> list[_EvidenceText]:
    result = list(fragments)
    while len(result) > expected:
        merge_at = next(
            (
                index
                for index in range(len(result) - 1)
                if _CONNECTOR.search(result[index].text)
            ),
            None,
        )
        if merge_at is None:
            merge_at = next(
                (
                    index
                    for index in range(len(result) - 1)
                    if len(result[index + 1].text.split()) <= 2
                ),
                None,
            )
        if merge_at is None:
            raise TableOfContentsTranscriptDerivationError(
                "TOC title fragments cannot be paired deterministically"
            )
        left = result[merge_at]
        right = result[merge_at + 1]
        result[merge_at : merge_at + 2] = [
            _EvidenceText(
                text=f"{left.text} {right.text}",
                references=_unique_references(
                    left.references,
                    right.references,
                ),
            )
        ]
    if len(result) != expected:
        raise TableOfContentsTranscriptDerivationError(
            "TOC section labels and titles have different cardinality"
        )
    return result


def _chapter_sections(
    chapter: _ChapterCandidate,
) -> tuple[_SectionCandidate, ...]:
    direct: list[_SectionCandidate] = []
    pending_labels: list[
        tuple[str, bool, bool, tuple[SourceReference, ...]]
    ] = []
    pending_titles: list[_EvidenceText] = []
    current_direct: int | None = None

    def flush_pending() -> None:
        nonlocal pending_labels, pending_titles, current_direct
        if not pending_labels:
            return
        titles = _merge_title_fragments(
            pending_titles,
            expected=len(pending_labels),
        )
        direct.extend(
            _SectionCandidate(
                label=label,
                title=title.text,
                marked_optional=optional,
                marked_advanced=advanced,
                references=_unique_references(references, title.references),
            )
            for (label, optional, advanced, references), title in zip(
                pending_labels,
                titles,
                strict=True,
            )
        )
        pending_labels = []
        pending_titles = []
        current_direct = None

    for evidence in chapter.body:
        for segment in _segments(evidence.text):
            if _is_noise(segment):
                continue
            matched = _section_match(segment)
            if matched is not None:
                label, title, optional, advanced = matched
                if title:
                    flush_pending()
                    direct.append(
                        _SectionCandidate(
                            label=label,
                            title=title,
                            marked_optional=optional,
                            marked_advanced=advanced,
                            references=evidence.references,
                        )
                    )
                    current_direct = len(direct) - 1
                else:
                    pending_labels.append(
                        (label, optional, advanced, evidence.references)
                    )
                    current_direct = None
                continue
            if _SECTION_LIKE.match(segment):
                raise TableOfContentsTranscriptDerivationError(
                    "TOC section contains an unsupported marker prefix"
                )
            if _UNIT.fullmatch(segment) or _CHAPTER.fullmatch(segment):
                continue
            if pending_labels:
                pending_titles.append(
                    _EvidenceText(segment, evidence.references)
                )
            elif current_direct is not None:
                current = direct[current_direct]
                direct[current_direct] = _SectionCandidate(
                    label=current.label,
                    title=f"{current.title} {segment}",
                    marked_optional=current.marked_optional,
                    marked_advanced=current.marked_advanced,
                    references=_unique_references(
                        current.references,
                        evidence.references,
                    ),
                )
    flush_pending()
    by_label: dict[str, _SectionCandidate] = {}
    for candidate in direct:
        major_number = int(candidate.label.partition(".")[0])
        if major_number != chapter.number:
            raise TableOfContentsTranscriptDerivationError(
                f"TOC section {candidate.label} differs from chapter "
                f"{chapter.number}"
            )
        if candidate.label in by_label:
            raise TableOfContentsTranscriptDerivationError(
                f"TOC section {candidate.label} is duplicated"
            )
        by_label[candidate.label] = candidate
    ordered = tuple(
        sorted(
            by_label.values(),
            key=lambda item: tuple(int(part) for part in item.label.split(".")),
        )
    )
    if not ordered or len(ordered) > _MAX_SECTIONS_PER_CHAPTER:
        raise TableOfContentsTranscriptDerivationError(
            "chapter section inventory is empty or exceeds its bound"
        )
    return ordered


def _parse_toc(
    transcript: SemanticTranscript,
) -> tuple[tuple[_UnitCandidate, ...], tuple[_EvidenceText, ...]]:
    toc = _toc_evidence(transcript)
    unit_data: list[
        tuple[str, str, tuple[SourceReference, ...], list[_ChapterCandidate]]
    ] = []
    current_unit: int | None = None
    current_chapter: tuple[
        int,
        str,
        bool,
        tuple[SourceReference, ...],
        list[_EvidenceText],
    ] | None = None
    supplemental: list[_EvidenceText] = []

    def flush_chapter() -> None:
        nonlocal current_chapter
        if current_chapter is None:
            return
        if current_unit is None:
            raise TableOfContentsTranscriptDerivationError(
                "TOC chapter appears before a unit heading"
            )
        number, title, optional, references, body = current_chapter
        unit_data[current_unit][3].append(
            _ChapterCandidate(
                number=number,
                title=title,
                marked_optional=optional,
                references=references,
                body=tuple(body),
            )
        )
        current_chapter = None

    for evidence in toc:
        normalized = " ".join(evidence.text.split())
        unit_match = _UNIT.fullmatch(normalized)
        if unit_match is not None:
            flush_chapter()
            label, title = unit_match.groups()
            unit_data.append(
                (
                    _normalize_unit_label(label),
                    title.strip(),
                    evidence.references,
                    [],
                )
            )
            current_unit = len(unit_data) - 1
            continue
        chapter_match = _CHAPTER.fullmatch(normalized)
        if chapter_match is not None:
            flush_chapter()
            marker, number, title = chapter_match.groups()
            current_chapter = (
                int(number),
                title.strip(),
                marker is not None,
                evidence.references,
                [],
            )
            continue
        if _CHAPTER_LIKE.fullmatch(normalized):
            raise TableOfContentsTranscriptDerivationError(
                "TOC chapter contains an unsupported marker prefix"
            )
        if _APPENDIX.fullmatch(normalized):
            flush_chapter()
            supplemental.append(evidence)
            continue
        if normalized.lower() in {"credits", "index"}:
            flush_chapter()
            continue
        if current_chapter is not None:
            current_chapter[4].append(evidence)
    flush_chapter()
    units = tuple(
        _UnitCandidate(
            label=label,
            title=title,
            references=references,
            chapters=tuple(chapters),
        )
        for label, title, references, chapters in unit_data
    )
    if not units or len(units) > _MAX_UNITS:
        raise TableOfContentsTranscriptDerivationError(
            "unit inventory is empty or exceeds its bound"
        )
    unit_labels: set[str] = set()
    chapter_numbers: set[int] = set()
    chapter_count = 0
    for unit in units:
        if unit.label in unit_labels:
            raise TableOfContentsTranscriptDerivationError(
                f"TOC unit {unit.label} is duplicated"
            )
        unit_labels.add(unit.label)
        if not unit.chapters:
            raise TableOfContentsTranscriptDerivationError(
                f"TOC unit {unit.label} has no chapters"
            )
        for chapter in unit.chapters:
            if chapter.number in chapter_numbers:
                raise TableOfContentsTranscriptDerivationError(
                    f"TOC chapter {chapter.number} is duplicated"
                )
            chapter_numbers.add(chapter.number)
            chapter_count += 1
            _chapter_sections(chapter)
    if chapter_count > _MAX_CHAPTERS:
        raise TableOfContentsTranscriptDerivationError(
            "chapter inventory exceeds its bound"
        )
    appendix_labels: set[str] = set()
    for evidence in supplemental:
        appendix = _APPENDIX.fullmatch(" ".join(evidence.text.split()))
        assert appendix is not None
        label = appendix.group(1)
        if label in appendix_labels:
            raise TableOfContentsTranscriptDerivationError(
                f"TOC appendix {label} is duplicated"
            )
        appendix_labels.add(label)
    return units, tuple(supplemental)


def _section_id(
    *,
    source_transcript_identity: str,
    kind: str,
    label: str,
    title: str,
    references: tuple[SourceReference, ...],
) -> str:
    return stable_id(
        "textbook-table-of-contents-derived-semantic-transcript-section",
        source_transcript_identity,
        kind,
        label,
        title,
        tuple(reference.span_id for reference in references),
    )


def _correct_title(
    value: str,
    *,
    corrections: Mapping[str, str],
    used_corrections: set[str],
) -> str:
    corrected = corrections.get(value, value)
    if corrected != value:
        used_corrections.add(value)
    return corrected


@dataclass(frozen=True, slots=True)
class TableOfContentsTranscriptDeriver:
    """Own one exact source transcript and its reviewed TOC corrections."""

    transcript: SemanticTranscript
    reviewed_title_corrections: Mapping[str, str] = field(
        default_factory=dict,
        repr=False,
    )

    def __post_init__(self) -> None:
        """Validate and freeze the complete derivation input."""
        if type(self.transcript) is not SemanticTranscript:
            raise TypeError("transcript must be a SemanticTranscript")
        corrections = self.reviewed_title_corrections
        if not isinstance(corrections, Mapping):
            raise TypeError("reviewed_title_corrections must be a mapping")
        if any(
            type(observed) is not str
            or not observed.strip()
            or type(corrected) is not str
            or not corrected.strip()
            for observed, corrected in corrections.items()
        ):
            raise ValueError(
                "reviewed_title_corrections must contain nonempty text"
            )
        object.__setattr__(
            self,
            "reviewed_title_corrections",
            MappingProxyType(dict(sorted(corrections.items()))),
        )

    def derive(self) -> SemanticTranscript:
        """Derive bounded unit, chapter, and major-section evidence."""
        transcript = self.transcript
        corrections = self.reviewed_title_corrections
        units, supplemental = _parse_toc(transcript)
        declared_provenance = {
            (reference.source_identity, reference.span_id)
            for reference in transcript.provenance
        }

        def validate_references(
            name: str,
            references: tuple[SourceReference, ...],
        ) -> None:
            if not references:
                raise TableOfContentsTranscriptDerivationError(
                    f"{name} has no source-span evidence"
                )
            if any(
                reference.source_identity != transcript.source_identity
                or (
                    reference.source_identity,
                    reference.span_id,
                )
                not in declared_provenance
                for reference in references
            ):
                raise TableOfContentsTranscriptDerivationError(
                    f"{name} has evidence outside transcript provenance"
                )

        observed_title_counts: dict[str, int] = {}

        def count_title(value: str) -> None:
            observed_title_counts[value] = (
                observed_title_counts.get(value, 0) + 1
            )

        for unit in units:
            validate_references(f"unit {unit.label}", unit.references)
            count_title(unit.title)
            for chapter in unit.chapters:
                validate_references(
                    f"chapter {chapter.number}",
                    chapter.references,
                )
                count_title(chapter.title)
                for section in _chapter_sections(chapter):
                    validate_references(
                        f"section {section.label}",
                        section.references,
                    )
                    count_title(section.title)
        for evidence in supplemental:
            appendix = _APPENDIX.fullmatch(" ".join(evidence.text.split()))
            if appendix is not None:
                validate_references(
                    f"appendix {appendix.group(1)}",
                    evidence.references,
                )
                count_title(appendix.group(2))
        ambiguous_corrections = tuple(
            observed
            for observed in corrections
            if observed_title_counts.get(observed) != 1
        )
        if ambiguous_corrections:
            raise TableOfContentsTranscriptDerivationError(
                "reviewed title corrections must match exactly one observed "
                "title: "
                + ", ".join(sorted(ambiguous_corrections))
            )
        used_corrections: set[str] = set()
        provenance: list[SourceReference] = []
        observed: set[tuple[str, str]] = set()

        def retain(references: tuple[SourceReference, ...]) -> None:
            for reference in references:
                key = (reference.source_identity, reference.span_id)
                if key not in observed:
                    observed.add(key)
                    provenance.append(reference)

        unit_sections: list[DocumentSection] = []
        signature: list[object] = []
        for unit in units:
            retain(unit.references)
            unit_title_value = _correct_title(
                unit.title,
                corrections=corrections,
                used_corrections=used_corrections,
            )
            chapter_sections: list[DocumentSection] = []
            chapter_signatures: list[object] = []
            for chapter in unit.chapters:
                retain(chapter.references)
                chapter_title_value = _correct_title(
                    chapter.title,
                    corrections=corrections,
                    used_corrections=used_corrections,
                )
                major_sections: list[DocumentSection] = []
                section_signatures: list[object] = []
                for section in _chapter_sections(chapter):
                    retain(section.references)
                    section_title_value = _correct_title(
                        section.title,
                        corrections=corrections,
                        used_corrections=used_corrections,
                    )
                    marker = (
                        ("*" if section.marked_optional else "")
                        + ("†" if section.marked_advanced else "")
                    )
                    section_title = (
                        f"{marker}{section.label} {section_title_value}"
                    )
                    major_sections.append(
                        DocumentSection(
                            id=_section_id(
                                source_transcript_identity=(
                                    transcript.transcript_identity
                                ),
                                kind="section",
                                label=section.label,
                                title=section_title_value,
                                references=section.references,
                            ),
                            title=section_title,
                            source_references=section.references,
                        )
                    )
                    section_signatures.append(
                        (
                            section.label,
                            section_title_value,
                            section.marked_optional,
                            section.marked_advanced,
                            tuple(
                                reference.span_id
                                for reference in section.references
                            ),
                        )
                    )
                chapter_marker = "*" if chapter.marked_optional else ""
                chapter_title = (
                    f"{chapter_marker}Chapter {chapter.number} "
                    f"{chapter_title_value}"
                )
                chapter_sections.append(
                    DocumentSection(
                        id=_section_id(
                            source_transcript_identity=(
                                transcript.transcript_identity
                            ),
                            kind="chapter",
                            label=str(chapter.number),
                            title=chapter_title_value,
                            references=chapter.references,
                        ),
                        title=chapter_title,
                        content=tuple(major_sections),
                        source_references=chapter.references,
                    )
                )
                chapter_signatures.append(
                    (
                        chapter.number,
                        chapter_title_value,
                        chapter.marked_optional,
                        tuple(section_signatures),
                    )
                )
            unit_title = f"Unit {unit.label} {unit_title_value}"
            unit_sections.append(
                DocumentSection(
                    id=_section_id(
                        source_transcript_identity=transcript.transcript_identity,
                        kind="unit",
                        label=unit.label,
                        title=unit_title_value,
                        references=unit.references,
                    ),
                    title=unit_title,
                    content=tuple(chapter_sections),
                    source_references=unit.references,
                )
            )
            signature.append(
                (unit.label, unit_title_value, tuple(chapter_signatures))
            )
        supplemental_sections: list[DocumentSection] = []
        for evidence in supplemental:
            normalized = " ".join(evidence.text.split())
            appendix = _APPENDIX.fullmatch(normalized)
            if appendix is None:
                continue
            label, title = appendix.groups()
            title = _correct_title(
                title,
                corrections=corrections,
                used_corrections=used_corrections,
            )
            retain(evidence.references)
            supplemental_sections.append(
                DocumentSection(
                    id=_section_id(
                        source_transcript_identity=transcript.transcript_identity,
                        kind="appendix",
                        label=label,
                        title=title,
                        references=evidence.references,
                    ),
                    title=f"Appendix {label} {title}",
                    source_references=evidence.references,
                )
            )
            signature.append(("appendix", label, title))
        if supplemental_sections:
            unit_sections.append(
                DocumentSection(
                    id=stable_id(
                        "textbook-table-of-contents-derived-semantic-transcript-section",
                        transcript.transcript_identity,
                        "supplemental",
                        tuple(section.id for section in supplemental_sections),
                    ),
                    title="Supplemental material",
                    content=tuple(supplemental_sections),
                    source_references=_unique_references(
                        *(
                            section.source_references
                            for section in supplemental_sections
                        )
                    ),
                )
            )
        unused_corrections = set(corrections) - used_corrections
        if unused_corrections:
            raise TableOfContentsTranscriptDerivationError(
                "reviewed title corrections do not match observed titles: "
                + ", ".join(sorted(unused_corrections))
            )
        if not provenance:
            raise TableOfContentsTranscriptDerivationError(
                "TOC structure has no exact source-span provenance"
            )
        limitations = (
            "Derived only from machine-readable table-of-contents text.",
            (
                "Body-heading agreement, structural completeness, and "
                "structural acceptance are not established."
            ),
            (
                "A leading asterisk preserves source-marked "
                "abbreviated-reading material; a dagger preserves material "
                "requiring greater quantum-mechanics familiarity."
            ),
            *(
                (
                    "Owner-reviewed title corrections were applied to "
                    "native-text OCR artifacts.",
                )
                if corrections
                else ()
            ),
            (
                "For curriculum mapping only; not locator evidence, "
                "scientific claim support, citation acceptance, rights "
                "clearance, source-version equivalence, or publication "
                "authority."
            ),
        )
        derived_transcript_identity = stable_id(
            "textbook-table-of-contents-derived-semantic-transcript",
            transcript.transcript_identity,
            transcript.source_identity,
            tuple(signature),
            tuple(corrections.items()),
            limitations,
            _DERIVATION_IMPLEMENTATION_NAME,
            _DERIVATION_IMPLEMENTATION_VERSION,
            _DERIVATION_CONTRACT_VERSION,
        )
        result = SemanticTranscript(
            id=stable_id(
                (
                    "textbook-table-of-contents-derived-"
                    "semantic-transcript-document"
                ),
                derived_transcript_identity,
            ),
            title=(
                f"{transcript.title} — table-of-contents-derived "
                "semantic transcript"
            ),
            sections=tuple(unit_sections),
            source_identity=transcript.source_identity,
            transcript_identity=derived_transcript_identity,
            provenance=tuple(provenance),
            source_span_ids=tuple(
                reference.span_id for reference in provenance
            ),
            complete=False,
            limitations=limitations,
        )
        if SemanticTranscript.from_json(result.to_json()) != result:
            raise TableOfContentsTranscriptDerivationError(
                "table-of-contents transcript canonical replay differs"
            )
        return result
