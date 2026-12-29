"""Safe deterministic HTML rendering for Mothership semantic documents."""

from __future__ import annotations

from collections.abc import Mapping
from html import escape
from types import MappingProxyType
from typing import ClassVar
from urllib.parse import quote

from projectkoios.docs.semantic.bibliographies.aggregator import (
    BibliographyAggregator,
)
from projectkoios.docs.semantic.bibliographies.bibliography import Bibliography
from projectkoios.docs.semantic.bibliographies.entry import BibliographyEntry
from projectkoios.docs.semantic.bibliographies.entry_field import (
    BibliographyEntryField,
)
from projectkoios.docs.semantic.blocks.code import CodeBlock
from projectkoios.docs.semantic.blocks.diagram import Diagram
from projectkoios.docs.semantic.blocks.display_math import DisplayMath
from projectkoios.docs.semantic.blocks.lists.bulleted import BulletedList
from projectkoios.docs.semantic.blocks.lists.numbered import NumberedList
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.proof import Proof
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.blocks.table import Table
from projectkoios.docs.semantic.citation import Citation
from projectkoios.docs.semantic.citation_item import CitationItem
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.inline_math import InlineMath
from projectkoios.docs.semantic.text import Text
from projectkoios.tasks.records import (
    DevelopmentTask,
    TaskDecompositionEdge,
    TaskDependencyEdge,
    TaskSourceBinding,
    TaskSourceMaterial,
)


class HtmlDocumentRenderer:
    """Derive one escaped standalone HTML presentation.

    Parameters
    ----------
    bibliography_entries
        Optional exact presentation text keyed by bibliography-entry identity.

    Notes
    -----
    The renderer is a downstream adapter for WWW and console consumers. It
    emits no raw semantic HTML, script, style, external URL, file, network,
    browser, acceptance, publication, or persistence effect. Opaque math and
    diagram source remain escaped text for a later trusted presentation layer.
    """

    __slots__ = ("_bibliography_entries",)

    MEDIA_TYPE: ClassVar[str] = "text/html; charset=utf-8"

    def __init__(
        self,
        *,
        bibliography_entries: Mapping[str, str] | None = None,
    ) -> None:
        """Store validated immutable bibliography presentation overrides.

        Parameters
        ----------
        bibliography_entries
            Optional mapping from semantic bibliography identity to exact
            human-readable presentation text.

        Raises
        ------
        TypeError
            The override is not a mapping of built-in strings.
        """

        if bibliography_entries is None:
            values: dict[str, str] = {}
        else:
            if not isinstance(bibliography_entries, Mapping):
                raise TypeError("bibliography_entries must be a mapping")
            if any(
                type(key) is not str or type(value) is not str
                for key, value in bibliography_entries.items()
            ):
                raise TypeError(
                    "bibliography_entries must map strings to strings"
                )
            values = dict(bibliography_entries)
        self._bibliography_entries: Mapping[str, str] = MappingProxyType(values)

    def render(self, *, document: SemanticDocument) -> str:
        """Render a semantic document as escaped standalone HTML.

        Parameters
        ----------
        document
            Authoritative semantic document or valid specialization.

        Returns
        -------
        str
            Deterministic HTML5 text ending with one newline.

        Raises
        ------
        TypeError
            ``document`` or a closed semantic member is unsupported.
        KeyError
            A citation references an absent bibliography identity.
        ValueError
            Bibliography identities conflict during aggregation or owner text
            contains a code point that cannot be emitted safely.
        """

        if not isinstance(document, SemanticDocument):
            raise TypeError("document must be a SemanticDocument")
        bibliography: Bibliography = BibliographyAggregator.aggregate(
            document=document
        )
        lines: list[str] = [
            "<!doctype html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="utf-8">',
            f"<title>{self._text(value=document.title)}</title>",
            "</head>",
            "<body>",
            (
                '<article class="semantic-document" '
                f'data-document-id="{self._attribute(value=document.id)}">'
            ),
            f"<h1>{self._text(value=document.title)}</h1>",
        ]
        for section in document.sections:
            lines.extend(
                self._render_section(
                    section=section,
                    heading_level=2,
                    bibliography=bibliography,
                )
            )
        if bibliography.entries:
            lines.extend(self._render_bibliography(bibliography=bibliography))
        lines.extend(["</article>", "</body>", "</html>"])
        return "\n".join(lines) + "\n"

    def _render_section(
        self,
        *,
        section: DocumentSection,
        heading_level: int,
        bibliography: Bibliography,
    ) -> list[str]:
        """Render one recursive section in semantic order.

        Parameters
        ----------
        section
            Section to present.
        heading_level
            Requested HTML heading level, capped at six.
        bibliography
            Aggregated bibliography used for citation resolution.

        Returns
        -------
        list[str]
            Complete section lines including the closing element.
        """

        level: int = min(heading_level, 6)
        lines: list[str] = [
            (
                '<section class="document-section" '
                f'data-section-id="{self._attribute(value=section.id)}">'
            ),
            f"<h{level}>{self._text(value=section.title)}</h{level}>",
        ]
        for item in section.content:
            if type(item) is DocumentSection:
                lines.extend(
                    self._render_section(
                        section=item,
                        heading_level=heading_level + 1,
                        bibliography=bibliography,
                    )
                )
            else:
                lines.extend(
                    self._render_block(
                        value=item,
                        heading_level=heading_level,
                        bibliography=bibliography,
                    )
                )
        lines.append("</section>")
        return lines

    def _render_block(
        self,
        *,
        value: object,
        heading_level: int,
        bibliography: Bibliography,
    ) -> list[str]:
        """Render one member of the closed semantic block union.

        Parameters
        ----------
        value
            Concrete semantic block or canonical Task record.
        heading_level
            Heading depth of the containing document section.
        bibliography
            Aggregated bibliography used for citation resolution.

        Returns
        -------
        list[str]
            HTML lines representing the block.

        Raises
        ------
        TypeError
            ``value`` is outside the closed supported union.
        """

        if type(value) is Paragraph:
            return [
                "<p>"
                + self._render_paragraph_content(
                    paragraph=value,
                    bibliography=bibliography,
                )
                + "</p>"
            ]
        if type(value) is DisplayMath:
            return self._render_display_math(value=value)
        if type(value) is Proof:
            return self._render_proof(
                proof=value,
                bibliography=bibliography,
            )
        if type(value) is BulletedList:
            return self._render_list(
                items=value.items,
                ordered=False,
                bibliography=bibliography,
            )
        if type(value) is NumberedList:
            return self._render_list(
                items=value.items,
                ordered=True,
                bibliography=bibliography,
            )
        if type(value) is Table:
            return self._render_table(table=value)
        if type(value) is CodeBlock:
            return self._render_code(
                source=value.source,
                language=value.language,
            )
        if type(value) is Diagram:
            return self._render_diagram(value=value)
        if type(value) is TaskSourceMaterial:
            return self._render_task_source(value=value)
        if type(value) is DevelopmentTask:
            return self._render_task(
                task=value,
                heading_level=min(heading_level + 1, 6),
            )
        if type(value) is TaskDecompositionEdge:
            return self._render_decomposition_edge(value=value)
        if type(value) is TaskDependencyEdge:
            return self._render_dependency_edge(value=value)
        raise TypeError(f"unsupported HTML block: {type(value).__name__}")

    def _render_paragraph_content(
        self,
        *,
        paragraph: Paragraph,
        bibliography: Bibliography,
    ) -> str:
        """Render ordered inline paragraph content.

        Parameters
        ----------
        paragraph
            Paragraph whose closed inline union is rendered.
        bibliography
            Aggregated bibliography used for citations.

        Returns
        -------
        str
            Escaped inline HTML.

        Raises
        ------
        TypeError
            An inline member is unsupported.
        """

        parts: list[str] = []
        for item in paragraph.content:
            if type(item) is Text:
                parts.append(self._text(value=item.value))
            elif type(item) is InlineMath:
                parts.append(self._render_inline_math(value=item))
            elif type(item) is Citation:
                parts.append(
                    self._render_citation(
                        citation=item,
                        bibliography=bibliography,
                    )
                )
            else:
                raise TypeError(
                    f"unsupported HTML inline value: {type(item).__name__}"
                )
        return "".join(parts)

    def _render_inline_math(self, *, value: InlineMath) -> str:
        """Render opaque inline mathematics as escaped source text.

        Parameters
        ----------
        value
            Inline mathematics with explicit notation and profile.

        Returns
        -------
        str
            Safe code element retaining notation metadata.
        """

        notation: str = value.notation.to_wire()
        return (
            '<code class="inline-math" '
            f'data-math-notation="{self._attribute(value=notation)}" '
            f'data-math-profile-id="{self._attribute(value=value.math_profile_id)}">'
            f"{self._text(value=value.expression)}</code>"
        )

    def _render_citation(
        self,
        *,
        citation: Citation,
        bibliography: Bibliography,
    ) -> str:
        """Render all items in one citation.

        Parameters
        ----------
        citation
            Ordered citation items.
        bibliography
            Aggregated bibliography used for identity resolution.

        Returns
        -------
        str
            Consecutive safe cite elements.
        """

        return "".join(
            self._render_citation_item(
                item=item,
                bibliography=bibliography,
            )
            for item in citation.items
        )

    def _render_citation_item(
        self,
        *,
        item: CitationItem,
        bibliography: Bibliography,
    ) -> str:
        """Render one citation item as an internal bibliography link.

        Parameters
        ----------
        item
            Citation item to resolve.
        bibliography
            Bibliography containing the referenced identity.

        Returns
        -------
        str
            Escaped cite element with a fragment-only link.

        Raises
        ------
        KeyError
            The bibliography does not contain ``item.reference_id``.
        """

        entry: BibliographyEntry = bibliography.entry_by_id(
            entry_id=item.reference_id
        )
        label: str = entry.citation_key
        if item.locator is not None:
            label += f", {item.locator.kind} {item.locator.value}"
        href: str = "#reference-" + self._fragment(value=entry.citation_key)
        return (
            '<cite class="citation">'
            f"{self._text(value=item.prefix or '')}"
            f'<a href="{href}">[{self._text(value=label)}]</a>'
            f"{self._text(value=item.suffix or '')}"
            "</cite>"
        )

    def _render_display_math(self, *, value: DisplayMath) -> list[str]:
        """Render opaque display mathematics without executing notation.

        Parameters
        ----------
        value
            Display mathematics to retain as escaped source text.

        Returns
        -------
        list[str]
            Safe figure and code lines.
        """

        attributes: list[str] = [
            'class="display-math"',
            (
                'data-math-notation="'
                f'{self._attribute(value=value.notation.to_wire())}"'
            ),
            (
                'data-math-profile-id="'
                f'{self._attribute(value=value.math_profile_id)}"'
            ),
        ]
        if value.label is not None:
            attributes.append(
                f'data-label="{self._attribute(value=value.label)}"'
            )
        return [
            "<figure " + " ".join(attributes) + ">",
            f"<pre><code>{self._text(value=value.expression)}</code></pre>",
            "</figure>",
        ]

    def _render_proof(
        self,
        *,
        proof: Proof,
        bibliography: Bibliography,
    ) -> list[str]:
        """Render a proof and its closed content sequence.

        Parameters
        ----------
        proof
            Proof record to present.
        bibliography
            Aggregated bibliography used by proof paragraphs.

        Returns
        -------
        list[str]
            Safe aside element retaining proof identity.
        """

        title: str = proof.title or "Proof"
        lines: list[str] = [
            (
                '<aside class="proof" '
                f'data-proof-id="{self._attribute(value=proof.id)}">'
            ),
            (
                '<p class="proof-title"><strong>'
                f"{self._text(value=title)}</strong></p>"
            ),
        ]
        for item in proof.content:
            if type(item) is Paragraph:
                lines.append(
                    "<p>"
                    + self._render_paragraph_content(
                        paragraph=item,
                        bibliography=bibliography,
                    )
                    + "</p>"
                )
            elif type(item) is DisplayMath:
                lines.extend(self._render_display_math(value=item))
            else:
                raise TypeError("proof contains an unsupported value")
        lines.append("</aside>")
        return lines

    def _render_list(
        self,
        *,
        items: tuple[Paragraph, ...],
        ordered: bool,
        bibliography: Bibliography,
    ) -> list[str]:
        """Render semantic paragraph items as an HTML list.

        Parameters
        ----------
        items
            Ordered paragraph items.
        ordered
            Whether ordinal meaning selects ``ol`` rather than ``ul``.
        bibliography
            Aggregated bibliography used by item citations.

        Returns
        -------
        list[str]
            Safe list lines.
        """

        tag: str = "ol" if ordered else "ul"
        lines: list[str] = [f"<{tag}>"]
        lines.extend(
            "<li>"
            + self._render_paragraph_content(
                paragraph=item,
                bibliography=bibliography,
            )
            + "</li>"
            for item in items
        )
        lines.append(f"</{tag}>")
        return lines

    def _render_table(self, *, table: Table) -> list[str]:
        """Render a rectangular semantic table.

        Parameters
        ----------
        table
            Validated table preserving column and row order.

        Returns
        -------
        list[str]
            Safe table, head, and body lines.
        """

        lines: list[str] = ["<table>", "<thead>", "<tr>"]
        lines.extend(
            f'<th scope="col">{self._multiline_text(value=column)}</th>'
            for column in table.columns
        )
        lines.extend(["</tr>", "</thead>", "<tbody>"])
        for row in table.rows:
            lines.append("<tr>")
            lines.extend(
                f"<td>{self._multiline_text(value=cell)}</td>"
                for cell in row.cells
            )
            lines.append("</tr>")
        lines.extend(["</tbody>", "</table>"])
        return lines

    def _render_code(
        self,
        *,
        source: str,
        language: str | None,
    ) -> list[str]:
        """Render code as escaped preformatted text.

        Parameters
        ----------
        source
            Exact semantic source text.
        language
            Optional owner-defined language label retained as data.

        Returns
        -------
        list[str]
            Safe pre and code element lines.
        """

        attribute: str = ""
        if language is not None:
            attribute = f' data-language="{self._attribute(value=language)}"'
        return [
            '<pre class="code-block"><code'
            + attribute
            + ">"
            + self._text(value=source)
            + "</code></pre>"
        ]

    def _render_diagram(self, *, value: Diagram) -> list[str]:
        """Render diagram source without executing its notation.

        Parameters
        ----------
        value
            Diagram containing opaque source and a closed notation label.

        Returns
        -------
        list[str]
            Safe figure retaining escaped diagram source.
        """

        notation: str = value.notation.to_wire()
        return [
            (
                '<figure class="diagram" data-diagram-notation="'
                f'{self._attribute(value=notation)}">'
            ),
            f"<pre><code>{self._text(value=value.source)}</code></pre>",
            "</figure>",
        ]

    def _render_task_source(self, *, value: TaskSourceMaterial) -> list[str]:
        """Render one canonical Task requirements source.

        Parameters
        ----------
        value
            Exact source material record.

        Returns
        -------
        list[str]
            Safe definition list retaining source evidence.
        """

        return [
            (
                '<dl class="task-source-material" data-source-id="'
                f'{self._attribute(value=value.source_id)}">'
            ),
            "<dt>Role</dt>",
            f"<dd>{self._text(value=value.role)}</dd>",
            "<dt>Repository path</dt>",
            f"<dd><code>{self._text(value=value.repository_path)}</code></dd>",
            "<dt>SHA-256</dt>",
            f"<dd><code>{self._text(value=value.sha256)}</code></dd>",
            "<dt>Byte count</dt>",
            f"<dd>{value.byte_count}</dd>",
            "</dl>",
        ]

    def _render_task(
        self,
        *,
        task: DevelopmentTask,
        heading_level: int,
    ) -> list[str]:
        """Render one canonical development task.

        Parameters
        ----------
        task
            Canonical Task-owned record.
        heading_level
            Heading depth selected by the containing section.

        Returns
        -------
        list[str]
            Safe task article preserving every represented task field.
        """

        lines: list[str] = [
            (
                '<article class="development-task" data-task-id="'
                f'{self._attribute(value=task.task_id)}">'
            ),
            (
                f"<h{heading_level}><code>"
                f"{self._text(value=task.task_id)}</code> — "
                f"{self._text(value=task.title)}</h{heading_level}>"
            ),
            (
                '<p class="task-objective">'
                f"{self._text(value=task.objective)}</p>"
            ),
        ]
        if task.value is not None or task.estimated_size is not None:
            lines.append('<dl class="task-metadata">')
            if task.value is not None:
                lines.extend(
                    [
                        "<dt>Value</dt>",
                        f"<dd>{self._text(value=task.value)}</dd>",
                    ]
                )
            if task.estimated_size is not None:
                lines.extend(
                    [
                        "<dt>Estimated size</dt>",
                        f"<dd>{self._text(value=task.estimated_size)}</dd>",
                    ]
                )
            lines.append("</dl>")
        fields: tuple[tuple[str, tuple[str, ...]], ...] = (
            ("Inputs", task.inputs),
            ("Outputs", task.outputs),
            ("Changes", task.changes),
            ("Acceptance", task.acceptance),
            ("Non-goals", task.non_goals),
        )
        for title, values in fields:
            lines.extend(self._render_task_field(title=title, values=values))
        lines.extend(
            self._render_source_bindings(bindings=task.source_bindings)
        )
        lines.append("</article>")
        return lines

    def _render_task_field(
        self,
        *,
        title: str,
        values: tuple[str, ...],
    ) -> list[str]:
        """Render one source-ordered Task statement field.

        Parameters
        ----------
        title
            Fixed field heading.
        values
            Ordered Task statements.

        Returns
        -------
        list[str]
            Safe section containing one list.
        """

        lines: list[str] = [
            '<section class="task-field">',
            f"<h6>{self._text(value=title)}</h6>",
            "<ul>",
        ]
        lines.extend(f"<li>{self._text(value=value)}</li>" for value in values)
        lines.extend(["</ul>", "</section>"])
        return lines

    def _render_source_bindings(
        self,
        *,
        bindings: tuple[TaskSourceBinding, ...],
    ) -> list[str]:
        """Render canonical Task source bindings.

        Parameters
        ----------
        bindings
            Nonempty source-ordered Task bindings.

        Returns
        -------
        list[str]
            Safe source-binding section.
        """

        lines: list[str] = [
            '<section class="task-source-bindings">',
            "<h6>Requirements sources</h6>",
            "<ul>",
        ]
        lines.extend(
            "<li><code>"
            + self._text(value=binding.source_id)
            + "</code>: "
            + self._text(value=binding.source_label)
            + "</li>"
            for binding in bindings
        )
        lines.extend(["</ul>", "</section>"])
        return lines

    def _render_decomposition_edge(
        self,
        *,
        value: TaskDecompositionEdge,
    ) -> list[str]:
        """Render one canonical Task decomposition edge.

        Parameters
        ----------
        value
            Parent-child contribution record.

        Returns
        -------
        list[str]
            Safe explanatory paragraph.
        """

        return [
            '<p class="task-decomposition-edge"><code>'
            + self._text(value=value.parent_task_id)
            + "</code> contains <code>"
            + self._text(value=value.child_task_id)
            + "</code>: "
            + self._text(value=value.contribution)
            + "</p>"
        ]

    def _render_dependency_edge(
        self,
        *,
        value: TaskDependencyEdge,
    ) -> list[str]:
        """Render one canonical Task dependency edge.

        Parameters
        ----------
        value
            Prerequisite-to-dependent dataflow record.

        Returns
        -------
        list[str]
            Safe explanatory paragraph.
        """

        return [
            '<p class="task-dependency-edge"><code>'
            + self._text(value=value.prerequisite_task_id)
            + "</code> output <code>"
            + self._text(value=value.prerequisite_output)
            + "</code> is required by <code>"
            + self._text(value=value.dependent_task_id)
            + "</code> input <code>"
            + self._text(value=value.dependent_input)
            + "</code>: "
            + self._text(value=value.rationale)
            + "</p>"
        ]

    def _render_bibliography(
        self,
        *,
        bibliography: Bibliography,
    ) -> list[str]:
        """Render the aggregated bibliography in semantic order.

        Parameters
        ----------
        bibliography
            Identity-consistent bibliography.

        Returns
        -------
        list[str]
            Safe references section with stable fragment targets.
        """

        lines: list[str] = [
            (
                '<section class="bibliography" '
                'aria-labelledby="references-heading">'
            ),
            '<h2 id="references-heading">References</h2>',
            "<ol>",
        ]
        for entry in bibliography.entries:
            entry_id: str = "reference-" + self._fragment(
                value=entry.citation_key
            )
            lines.append(
                f'<li id="{entry_id}" data-reference-id="'
                f'{self._attribute(value=entry.id)}" data-entry-type="'
                f'{self._attribute(value=entry.entry_type.to_wire())}">'
                f"{self._text(value=self._bibliography_entry(entry=entry))}"
                "</li>"
            )
        lines.extend(["</ol>", "</section>"])
        return lines

    def _bibliography_entry(self, *, entry: BibliographyEntry) -> str:
        """Select deterministic human-readable bibliography text.

        Parameters
        ----------
        entry
            Semantic bibliography entry.

        Returns
        -------
        str
            Owner override, selected conventional fields, or citation key.
        """

        override: str | None = self._bibliography_entries.get(entry.id)
        if override is not None:
            return override
        fields: Mapping[str, BibliographyEntryField] = entry.fields_by_name()
        values: tuple[str, ...] = tuple(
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
        return ". ".join(values) if values else entry.citation_key

    @staticmethod
    def _text(*, value: str) -> str:
        """Escape semantic text for an HTML text node.

        Parameters
        ----------
        value
            Exact owner-provided text.

        Returns
        -------
        str
            HTML-escaped text with quotes left as text.
        """

        HtmlDocumentRenderer._require_representable(value=value)
        return escape(value, quote=False)

    @staticmethod
    def _attribute(*, value: str) -> str:
        """Escape owner-provided text for a quoted HTML attribute.

        Parameters
        ----------
        value
            Exact owner-provided attribute value.

        Returns
        -------
        str
            HTML-escaped attribute text including quote escaping.
        """

        HtmlDocumentRenderer._require_representable(value=value)
        return escape(value, quote=True)

    @staticmethod
    def _require_representable(*, value: str) -> None:
        """Reject code points that cannot form stable safe HTML text.

        Parameters
        ----------
        value
            Owner-provided text before escaping.

        Raises
        ------
        ValueError
            Text contains NUL, a forbidden C0 control, or a surrogate.
        """

        for character in value:
            code_point: int = ord(character)
            if (
                code_point == 0
                or (code_point < 32 and character not in "\t\n\r")
                or 0xD800 <= code_point <= 0xDFFF
            ):
                raise ValueError(
                    "owner text contains an unsupported HTML code point"
                )

    @classmethod
    def _multiline_text(cls, *, value: str) -> str:
        """Escape table text and retain explicit line boundaries.

        Parameters
        ----------
        value
            Exact semantic table text.

        Returns
        -------
        str
            Escaped text with source line breaks represented by ``br``.
        """

        normalized: str = value.replace("\r\n", "\n").replace("\r", "\n")
        return "<br>".join(
            cls._text(value=part) for part in normalized.split("\n")
        )

    @staticmethod
    def _fragment(*, value: str) -> str:
        """Return an injective URL-fragment component.

        Parameters
        ----------
        value
            Citation key used only for an internal fragment target.

        Returns
        -------
        str
            UTF-8 percent-encoded component with no owner-controlled syntax.
        """

        return quote(value, safe="")
