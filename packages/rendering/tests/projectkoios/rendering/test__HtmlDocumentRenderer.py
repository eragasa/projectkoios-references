"""Software-verification evidence for the downstream HTML renderer.

The tests exercise deterministic bytes, closed semantic-block coverage,
owner-data escaping, source immutability, and fail-closed public inputs. They do
not establish browser appearance, accessibility acceptance, publication
readiness, or safe behavior by a later consumer that modifies the output.
"""

from __future__ import annotations

from collections.abc import Mapping
from html.parser import HTMLParser
from typing import cast

import pytest
from projectkoios.docs.semantic.bibliographies.bibliography import Bibliography
from projectkoios.docs.semantic.bibliographies.entry import BibliographyEntry
from projectkoios.docs.semantic.bibliographies.entry_field import (
    BibliographyEntryField,
)
from projectkoios.docs.semantic.bibliographies.type import BibliographyEntryType
from projectkoios.docs.semantic.blocks.code import CodeBlock
from projectkoios.docs.semantic.blocks.diagram import Diagram, DiagramNotation
from projectkoios.docs.semantic.blocks.display_math import DisplayMath
from projectkoios.docs.semantic.blocks.lists.bulleted import BulletedList
from projectkoios.docs.semantic.blocks.lists.numbered import NumberedList
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.proof import Proof
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.blocks.table import Table, TableRow
from projectkoios.docs.semantic.citation import Citation
from projectkoios.docs.semantic.citation_item import CitationItem
from projectkoios.docs.semantic.citation_locator import CitationLocator
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.inline_math import InlineMath
from projectkoios.docs.semantic.math_notation import MathNotation
from projectkoios.docs.semantic.text import Text
from projectkoios.rendering.html import HtmlDocumentRenderer
from projectkoios.tasks.records import (
    DevelopmentTask,
    TaskDecompositionEdge,
    TaskDependencyEdge,
    TaskSourceBinding,
    TaskSourceMaterial,
)

_REFERENCE_ID: str = "reference:sha256:" + "1" * 64


class _HtmlProbe(HTMLParser):
    """Collect parsed element and attribute names from rendered HTML."""

    def __init__(self) -> None:
        """Initialize empty parser observations."""

        super().__init__(convert_charrefs=True)
        self.tags: list[str] = []
        self.attribute_names: list[str] = []

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        """Record one parsed start tag and its attribute names.

        Parameters
        ----------
        tag
            Parsed HTML tag name.
        attrs
            Parsed attribute names and decoded values.
        """

        self.tags.append(tag)
        self.attribute_names.extend(name for name, _value in attrs)


class TestHtmlDocumentRenderer:
    """Own routine consumer evidence for safe deterministic HTML text."""

    @staticmethod
    def _document() -> SemanticDocument:
        """Return the independently specified exact-output fixture.

        Returns
        -------
        projectkoios.docs.semantic.document.SemanticDocument
            Document containing escaped prose, opaque math, a citation, and a
            bibliography entry.
        """

        bibliography: Bibliography = Bibliography(
            entries=(
                BibliographyEntry(
                    id=_REFERENCE_ID,
                    citation_key="Key2024",
                    entry_type=BibliographyEntryType.ARTICLE,
                    fields=(
                        BibliographyEntryField(
                            name="author",
                            value="Author & Co.",
                        ),
                        BibliographyEntryField(
                            name="title",
                            value="Title <Bound>",
                        ),
                        BibliographyEntryField(name="year", value="2024"),
                    ),
                ),
            )
        )
        paragraph: Paragraph = Paragraph(
            content=(
                Text(value="Bound & "),
                InlineMath(
                    expression="x^2 < 4",
                    notation=MathNotation.LATEX,
                    math_profile_id='math-profile"x',
                ),
                Text(value=" follows "),
                Citation(
                    items=(
                        CitationItem(
                            reference_id=_REFERENCE_ID,
                            locator=CitationLocator(
                                kind="page",
                                value="42",
                            ),
                            prefix="see ",
                            suffix=".",
                        ),
                    )
                ),
            )
        )
        return SemanticDocument(
            id='doc"<1>',
            title="Renderer & <contract>",
            sections=(
                DocumentSection(
                    id='result"1',
                    title="Result <1>",
                    content=(
                        paragraph,
                        DisplayMath(
                            expression=r"x^2 \leq 4 & y",
                            notation=MathNotation.LATEX,
                            math_profile_id=("projectkoios-math-latex-v1"),
                            label='bound"1',
                        ),
                    ),
                    bibliography=bibliography,
                ),
            ),
        )

    def test__render__matches_exact_standalone_html(self) -> None:
        """Require exact safe HTML bytes and unchanged semantic input.

        Notes
        -----
        The literal is maintained independently of renderer assembly logic. It
        verifies representation, escaping, and ordering rather than visual
        equivalence in a browser.
        """

        document: SemanticDocument = self._document()

        assert HtmlDocumentRenderer().render(document=document) == (
            "<!doctype html>\n"
            '<html lang="en">\n'
            "<head>\n"
            '<meta charset="utf-8">\n'
            "<title>Renderer &amp; &lt;contract&gt;</title>\n"
            "</head>\n"
            "<body>\n"
            '<article class="semantic-document" '
            'data-document-id="doc&quot;&lt;1&gt;">\n'
            "<h1>Renderer &amp; &lt;contract&gt;</h1>\n"
            '<section class="document-section" '
            'data-section-id="result&quot;1">\n'
            "<h2>Result &lt;1&gt;</h2>\n"
            '<p>Bound &amp; <code class="inline-math" '
            'data-math-notation="latex" '
            'data-math-profile-id="math-profile&quot;x">'
            "x^2 &lt; 4</code> follows "
            '<cite class="citation">see '
            '<a href="#reference-Key2024">'
            "[Key2024, page 42]</a>.</cite></p>\n"
            '<figure class="display-math" '
            'data-math-notation="latex" '
            'data-math-profile-id="projectkoios-math-latex-v1" '
            'data-label="bound&quot;1">\n'
            "<pre><code>x^2 \\leq 4 &amp; y</code></pre>\n"
            "</figure>\n"
            "</section>\n"
            '<section class="bibliography" '
            'aria-labelledby="references-heading">\n'
            '<h2 id="references-heading">References</h2>\n'
            "<ol>\n"
            '<li id="reference-Key2024" '
            'data-reference-id="reference:sha256:'
            + "1"
            * 64
            + '" data-entry-type="article">'
            "Author &amp; Co.. Title &lt;Bound&gt;. 2024</li>\n"
            "</ol>\n"
            "</section>\n"
            "</article>\n"
            "</body>\n"
            "</html>\n"
        )

    def test__render__does_not_mutate_the_semantic_document(self) -> None:
        """Preserve the complete immutable semantic input value.

        Notes
        -----
        Exact equality with an independently constructed value establishes the
        final represented state only; it makes no publication claim.
        """

        document: SemanticDocument = self._document()
        expected: SemanticDocument = self._document()

        HtmlDocumentRenderer().render(document=document)

        assert document == expected

    def test__media_type__identifies_utf8_html(self) -> None:
        """Expose the exact media type required by transport consumers.

        Notes
        -----
        Exact equality establishes only the renderer's public label, not an
        HTTP response or console presentation contract.
        """

        assert HtmlDocumentRenderer.MEDIA_TYPE == "text/html; charset=utf-8"

    def test__init__copies_bibliography_overrides(self) -> None:
        """Snapshot caller-owned override mappings at construction.

        Notes
        -----
        Mutation of the caller's dictionary after construction must not alter
        later renderer output.
        """

        overrides: dict[str, str] = {_REFERENCE_ID: "Original entry"}
        renderer: HtmlDocumentRenderer = HtmlDocumentRenderer(
            bibliography_entries=overrides
        )
        overrides[_REFERENCE_ID] = "Changed entry"

        rendered: str = renderer.render(document=self._document())

        assert "Original entry" in rendered
        assert "Changed entry" not in rendered

    def test__render__covers_the_closed_block_and_task_union(self) -> None:
        """Require explicit output for every remaining supported block kind.

        Notes
        -----
        Required fragments establish dispatch and represented-field coverage;
        the dedicated representative test owns the complete byte contract.
        """

        paragraph: Paragraph = Paragraph(content=(Text(value="Item"),))
        source: TaskSourceMaterial = TaskSourceMaterial(
            source_id="requirements",
            role="requirements_source",
            repository_path="docs/requirements.md",
            sha256="2" * 64,
            byte_count=10,
        )
        task: DevelopmentTask = DevelopmentTask(
            task_id="render-document",
            title="Render document",
            objective="Derive HTML.",
            inputs=("semantic document",),
            outputs=("HTML",),
            acceptance=("Output is deterministic.",),
            non_goals=("Publish output.",),
            changes=("Render every closed block.",),
            value="presentation",
            estimated_size="small",
            source_bindings=(
                TaskSourceBinding(
                    source_id=source.source_id,
                    source_label="Requirements",
                ),
            ),
        )
        document: SemanticDocument = SemanticDocument(
            id="projectkoios.rendering.blocks",
            title="Blocks",
            sections=(
                DocumentSection(
                    id="blocks",
                    title="Blocks",
                    content=(
                        Proof(id="proof", content=(paragraph,)),
                        BulletedList(items=(paragraph,)),
                        NumberedList(items=(paragraph,)),
                        Table(
                            columns=("Name",),
                            rows=(TableRow(cells=("Value\ncontinued",)),),
                        ),
                        CodeBlock(source="value < 2", language="python"),
                        Diagram(
                            source="flowchart TD\n    A --> B",
                            notation=DiagramNotation.MERMAID,
                        ),
                        source,
                        task,
                        TaskDecompositionEdge(
                            parent_task_id="render-document",
                            child_task_id="render-html",
                            contribution="Provides HTML.",
                        ),
                        TaskDependencyEdge(
                            prerequisite_task_id="render-html",
                            prerequisite_output="HTML",
                            dependent_task_id="render-document",
                            dependent_input="semantic document",
                            rationale="Presentation consumes semantics.",
                        ),
                    ),
                ),
            ),
        )

        rendered: str = HtmlDocumentRenderer().render(document=document)

        assert '<aside class="proof" data-proof-id="proof">' in rendered
        assert "<ul>\n<li>Item</li>\n</ul>" in rendered
        assert "<ol>\n<li>Item</li>\n</ol>" in rendered
        assert "<td>Value<br>continued</td>" in rendered
        assert (
            '<pre class="code-block"><code data-language="python">'
            "value &lt; 2</code></pre>" in rendered
        )
        assert (
            '<figure class="diagram" data-diagram-notation="mermaid">'
            in rendered
        )
        assert (
            '<dl class="task-source-material" data-source-id="requirements">'
            in rendered
        )
        assert "<dt>Role</dt>\n<dd>requirements_source</dd>" in rendered
        assert (
            '<article class="development-task" data-task-id="render-document">'
            in rendered
        )
        assert "<dt>Value</dt>\n<dd>presentation</dd>" in rendered
        assert "<dt>Estimated size</dt>\n<dd>small</dd>" in rendered
        assert "<h6>Requirements sources</h6>" in rendered
        assert '<p class="task-decomposition-edge">' in rendered
        assert '<p class="task-dependency-edge">' in rendered

    def test__render__escapes_hostile_owner_text_and_attributes(self) -> None:
        """Prevent owner text from creating elements or event attributes.

        Notes
        -----
        This verifies the renderer output only. A WWW consumer must still avoid
        modifying the bytes or combining them with untrusted raw markup.
        """

        citation_key: str = 'bad"><script'
        reference_id: str = 'reference" onmouseover="alert(1)'
        bibliography: Bibliography = Bibliography(
            entries=(
                BibliographyEntry(
                    id=reference_id,
                    citation_key=citation_key,
                    entry_type=BibliographyEntryType.MISC,
                    fields=(
                        BibliographyEntryField(
                            name="title",
                            value="Fallback",
                        ),
                    ),
                ),
            )
        )
        document: SemanticDocument = SemanticDocument(
            id='doc" onmouseover="alert(1)',
            title="</title><script>alert(1)</script>",
            sections=(
                DocumentSection(
                    id='section" onclick="alert(1)',
                    title="<img src=x onerror=alert(1)>",
                    content=(
                        Paragraph(
                            content=(
                                Text(value="<svg onload=alert(1)>&"),
                                Citation(
                                    items=(
                                        CitationItem(
                                            reference_id=reference_id,
                                        ),
                                    )
                                ),
                            )
                        ),
                        CodeBlock(
                            source="</code><script>alert(1)</script>",
                            language="python",
                        ),
                    ),
                    bibliography=bibliography,
                ),
            ),
        )
        renderer: HtmlDocumentRenderer = HtmlDocumentRenderer(
            bibliography_entries={
                reference_id: "</li><script>alert(1)</script>"
            }
        )

        rendered: str = renderer.render(document=document)
        probe: _HtmlProbe = _HtmlProbe()
        probe.feed(rendered)

        assert "<script" not in rendered
        assert "<img" not in rendered
        assert "<svg" not in rendered
        assert "script" not in probe.tags
        assert "img" not in probe.tags
        assert "svg" not in probe.tags
        assert not any(name.startswith("on") for name in probe.attribute_names)
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in rendered
        assert "&lt;img src=x onerror=alert(1)&gt;" in rendered
        assert "#reference-bad%22%3E%3Cscript" in rendered

    def test__init__rejects_non_string_bibliography_key(self) -> None:
        """Reject a bibliography override whose identity is not text.

        Notes
        -----
        A narrow static cast admits the deliberately invalid key. Acceptance
        requires the public constructor's exact configuration error class.
        """

        malformed: Mapping[str, str] = cast(
            Mapping[str, str],
            {1: "entry"},
        )

        with pytest.raises(
            expected_exception=TypeError,
            match="must map strings to strings",
        ):
            HtmlDocumentRenderer(bibliography_entries=malformed)

    def test__init__rejects_non_string_bibliography_value(self) -> None:
        """Reject a bibliography override whose display value is not text.

        Notes
        -----
        A narrow static cast admits the deliberately invalid value. Acceptance
        requires the public constructor's exact configuration error class.
        """

        malformed: Mapping[str, str] = cast(
            Mapping[str, str],
            {"reference": 1},
        )

        with pytest.raises(
            expected_exception=TypeError,
            match="must map strings to strings",
        ):
            HtmlDocumentRenderer(bibliography_entries=malformed)

    def test__render__rejects_non_document_input(self) -> None:
        """Reject an object outside the nominal semantic-document boundary.

        Notes
        -----
        The call-site cast is limited to this wrong-type partition. Acceptance
        requires rejection before any output is returned.
        """

        renderer: HtmlDocumentRenderer = HtmlDocumentRenderer()

        with pytest.raises(
            expected_exception=TypeError,
            match="document must be a SemanticDocument",
        ):
            renderer.render(document=cast(SemanticDocument, object()))

    def test__render__rejects_unsupported_html_code_point(self) -> None:
        """Reject NUL rather than emitting unstable browser input.

        Notes
        -----
        The semantic model admits this synthetic string, so the renderer owns
        the output-representation check. This does not exercise a browser.
        """

        unsupported_text: SemanticDocument = SemanticDocument(
            id="unsupported-text",
            title="Unsupported text",
            sections=(
                DocumentSection(
                    id="body",
                    title="Body",
                    content=(Paragraph(content=(Text(value="bad\x00text"),)),),
                ),
            ),
        )

        with pytest.raises(
            expected_exception=ValueError,
            match="unsupported HTML code point",
        ):
            HtmlDocumentRenderer().render(document=unsupported_text)

    def test__render__rejects_unresolved_citation_identity(self) -> None:
        """Propagate a missing bibliography identity as a closed failure.

        Notes
        -----
        The document is otherwise valid. Acceptance requires the canonical
        bibliography lookup failure rather than invented citation text.
        """

        missing_reference: SemanticDocument = SemanticDocument(
            id="missing-reference",
            title="Missing reference",
            sections=(
                DocumentSection(
                    id="body",
                    title="Body",
                    content=(
                        Paragraph(
                            content=(
                                Citation(
                                    items=(
                                        CitationItem(
                                            reference_id="absent-reference",
                                        ),
                                    )
                                ),
                            )
                        ),
                    ),
                ),
            ),
        )

        with pytest.raises(expected_exception=KeyError):
            HtmlDocumentRenderer().render(document=missing_reference)
