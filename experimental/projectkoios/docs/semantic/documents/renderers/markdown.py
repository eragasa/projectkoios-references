"""Deterministic Markdown rendering for semantic documents."""

from __future__ import annotations

import re
from collections.abc import Mapping
from types import MappingProxyType

from ...bibliographies.bibliography import Bibliography
from ...bibliographies.entry import BibliographyEntry
from ...citation import Citation
from ...citation_item import CitationItem
from ...display_math import DisplayMath
from ...inline_math import InlineMath
from ...paragraph import Paragraph
from ...proofs.proof import Proof
from ...tasks.definitions.development import DevelopmentTask
from ...tasks.graphs.decomposition import TaskDecompositionEdge
from ...tasks.graphs.dependency import TaskDependencyEdge
from ...tasks.sources.material import TaskSourceMaterial
from ...text import Text
from ..bibliographies.aggregator import BibliographyAggregator
from ..blocks.code import CodeBlock
from ..diagrams.diagram import Diagram
from ..document import Document
from ..lists.bulleted import BulletedList
from ..lists.numbered import NumberedList
from ..sections.section import DocumentSection
from ..tables.table import Table
from .renderer import DocumentRenderer
from .type import DocumentRendererType

_FOOTNOTE_LABEL_PATTERN = re.compile(r"^[A-Za-z0-9_.:-]+$")


class MarkdownDocumentRenderer(DocumentRenderer[str]):
    """Render semantic documents to portable Markdown and footnotes."""

    __slots__ = ("_bibliography_entries",)

    def __init__(
        self,
        *,
        bibliography_entries: Mapping[str, str] | None = None,
    ) -> None:
        self._bibliography_entries = MappingProxyType(
            dict(bibliography_entries or {})
        )

    @classmethod
    def renderer_type(cls) -> DocumentRendererType:
        return DocumentRendererType.MARKDOWN

    def render(self, document: Document) -> str:
        if not isinstance(document, Document):
            raise TypeError("document must be a Document")
        bibliography = BibliographyAggregator.aggregate(document)
        definitions: dict[str, str] = {}
        blocks = [f"# {document.title}"]
        blocks.extend(
            self._render_section(
                section,
                heading_level=2,
                definitions=definitions,
                bibliography=bibliography,
            )
            for section in document.sections
        )
        for entry in bibliography.entries:
            label = self._citation_key(entry)
            self._record_definition(
                definitions,
                label=label,
                text=self._bibliography_entry(entry),
            )
        if definitions:
            definition_lines = ["## References"]
            definition_lines.extend(
                f"[^{label}]: {text}" for label, text in definitions.items()
            )
            blocks.append("\n".join(definition_lines))
        return "\n\n".join(block.rstrip() for block in blocks) + "\n"

    def _render_section(
        self,
        section: DocumentSection,
        *,
        heading_level: int,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        marker = "#" * min(heading_level, 6)
        blocks = [f"{marker} {section.title}"]
        for item in section.content:
            if type(item) is DocumentSection:
                blocks.append(
                    self._render_section(
                        item,
                        heading_level=heading_level + 1,
                        definitions=definitions,
                        bibliography=bibliography,
                    )
                )
            else:
                blocks.append(
                    self._render_block(
                        item,
                        definitions=definitions,
                        bibliography=bibliography,
                    )
                )
        return "\n\n".join(block.rstrip() for block in blocks)

    def _render_block(
        self,
        value: object,
        *,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        if type(value) is Paragraph:
            return self._render_paragraph(
                value,
                definitions=definitions,
                bibliography=bibliography,
            )
        if type(value) is DisplayMath:
            return self._render_display_math(value)
        if type(value) is Proof:
            return self._render_proof(
                value,
                definitions=definitions,
                bibliography=bibliography,
            )
        if type(value) is BulletedList:
            return self._render_list(
                value.items,
                marker="-",
                definitions=definitions,
                bibliography=bibliography,
            )
        if type(value) is NumberedList:
            return self._render_list(
                value.items,
                marker="1.",
                definitions=definitions,
                bibliography=bibliography,
            )
        if type(value) is Table:
            return self._render_table(value)
        if type(value) is CodeBlock:
            return self._render_code(value.source, language=value.language)
        if type(value) is Diagram:
            return self._render_code(
                value.source,
                language=value.notation.to_wire(),
            )
        if type(value) is TaskSourceMaterial:
            return (
                f"- Requirements source `{value.source_id}`: "
                f"`{value.repository_path}` (`{value.sha256}`, "
                f"{value.byte_count} bytes)"
            )
        if type(value) is DevelopmentTask:
            return self._render_task(value)
        if type(value) is TaskDecompositionEdge:
            return (
                f"- `{value.parent_task_id}` contains "
                f"`{value.child_task_id}`: {value.contribution}"
            )
        if type(value) is TaskDependencyEdge:
            return (
                f"- `{value.prerequisite_task_id}` output "
                f"`{value.prerequisite_output}` is required by "
                f"`{value.dependent_task_id}` input "
                f"`{value.dependent_input}`: {value.rationale}"
            )
        raise TypeError(f"unsupported Markdown block: {type(value).__name__}")

    def _render_paragraph(
        self,
        paragraph: Paragraph,
        *,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        parts: list[str] = []
        for item in paragraph.content:
            if type(item) is Text:
                parts.append(item.value)
            elif type(item) is InlineMath:
                parts.append(f"${item.expression}$")
            elif type(item) is Citation:
                parts.append(
                    self._render_citation(
                        item,
                        definitions=definitions,
                        bibliography=bibliography,
                    )
                )
            else:
                raise TypeError(
                    f"unsupported Markdown inline value: {type(item).__name__}"
                )
        return "".join(parts)

    def _render_citation(
        self,
        citation: Citation,
        *,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        return "".join(
            self._render_citation_item(
                item,
                definitions=definitions,
                bibliography=bibliography,
            )
            for item in citation.items
        )

    def _render_citation_item(
        self,
        item: CitationItem,
        *,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        entry = bibliography.entry_by_id(item.reference_id)
        label = self._citation_key(entry)
        definition = self._bibliography_entry(entry)
        if item.locator is not None:
            locator_kind = self._label_part(item.locator.kind)
            locator_value = self._label_part(item.locator.value)
            label = f"{label}:{locator_kind}:{locator_value}"
            definition += f"; {item.locator.kind} {item.locator.value}"
        self._record_definition(
            definitions,
            label=label,
            text=definition,
        )
        return f"{item.prefix or ''}[^{label}]{item.suffix or ''}"

    def _render_proof(
        self,
        proof: Proof,
        *,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        title = proof.title or "Proof"
        blocks = [f"**{title}.**"]
        for item in proof.content:
            if type(item) is Paragraph:
                blocks.append(
                    self._render_paragraph(
                        item,
                        definitions=definitions,
                        bibliography=bibliography,
                    )
                )
            elif type(item) is DisplayMath:
                blocks.append(self._render_display_math(item))
            else:
                raise TypeError("proof contains an unsupported value")
        return "\n\n".join(blocks)

    @staticmethod
    def _render_display_math(value: DisplayMath) -> str:
        label = f" {{#{value.label}}}" if value.label is not None else ""
        return f"$$\n{value.expression}\n$${label}"

    def _render_list(
        self,
        items: tuple[Paragraph, ...],
        *,
        marker: str,
        definitions: dict[str, str],
        bibliography: Bibliography,
    ) -> str:
        lines: list[str] = []
        for item in items:
            rendered = self._render_paragraph(
                item,
                definitions=definitions,
                bibliography=bibliography,
            )
            parts = rendered.splitlines() or [""]
            lines.append(f"{marker} {parts[0]}")
            lines.extend(f"   {line}" for line in parts[1:])
        return "\n".join(lines)

    @staticmethod
    def _render_table(table: Table) -> str:
        def cell(value: str) -> str:
            return value.replace("|", r"\|").replace("\n", "<br>")

        lines = [
            "| " + " | ".join(cell(value) for value in table.columns) + " |",
            "| " + " | ".join("---" for _ in table.columns) + " |",
        ]
        lines.extend(
            "| " + " | ".join(cell(value) for value in row.cells) + " |"
            for row in table.rows
        )
        return "\n".join(lines)

    @staticmethod
    def _render_code(source: str, *, language: str | None) -> str:
        longest = max(
            (len(match.group()) for match in re.finditer(r"`+", source)),
            default=0,
        )
        fence = "`" * max(3, longest + 1)
        body = source if source.endswith("\n") else source + "\n"
        return f"{fence}{language or ''}\n{body}{fence}"

    @staticmethod
    def _render_task(task: DevelopmentTask) -> str:
        blocks = [f"### `{task.task_id}` — {task.title}", task.objective]
        fields = (
            ("Inputs", task.inputs),
            ("Outputs", task.outputs),
            ("Changes", task.changes),
            ("Acceptance", task.acceptance),
            ("Non-goals", task.non_goals),
        )
        for title, values in fields:
            blocks.append(
                f"**{title}**\n" + "\n".join(f"- {value}" for value in values)
            )
        return "\n\n".join(blocks)

    @staticmethod
    def _citation_key(entry: BibliographyEntry) -> str:
        if _FOOTNOTE_LABEL_PATTERN.fullmatch(entry.citekey) is None:
            raise ValueError("citekey cannot form a Markdown footnote label")
        return entry.citekey

    def _bibliography_entry(self, entry: BibliographyEntry) -> str:
        override = self._bibliography_entries.get(entry.id)
        if override is not None:
            return override
        fields = entry.fields_by_name()
        values = tuple(
            fields[name].value
            for name in (
                "author",
                "editor",
                "title",
                "journaltitle",
                "booktitle",
                "publisher",
                "date",
                "year",
            )
            if name in fields
        )
        return ". ".join(values) if values else entry.citekey

    @staticmethod
    def _label_part(value: str) -> str:
        label = re.sub(r"[^A-Za-z0-9_.-]+", "-", value).strip("-")
        if not label:
            raise ValueError("citation locator cannot form a footnote label")
        return label

    @staticmethod
    def _record_definition(
        definitions: dict[str, str],
        *,
        label: str,
        text: str,
    ) -> None:
        existing = definitions.get(label)
        if existing is not None and existing != text:
            raise ValueError(f"footnote label {label!r} has conflicting text")
        definitions.setdefault(label, text)
