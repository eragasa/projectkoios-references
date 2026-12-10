"""Consumer evidence for the Mothership semantic-document boundary.

These checks establish that References can consume the pinned renderer-neutral
model and deterministic renderers. They do not establish document acceptance,
publication readiness, or fidelity to an external source.
"""

from __future__ import annotations

import json

import jsonschema
from projectkoios.docs.renderers.latex import LatexDocumentRenderer
from projectkoios.docs.renderers.markdown import MarkdownDocumentRenderer
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.text import Text


class TestSemanticDocumentConsumer:
    """Verify the exact semantic-document surface consumed by References."""

    @staticmethod
    def _document() -> SemanticDocument:
        """Return an independently specified immutable consumer fixture.

        Returns
        -------
        projectkoios.docs.semantic.document.SemanticDocument
            Minimal document whose identity, hierarchy, and prose are fixed by
            this consumer test rather than copied from renderer output.
        """

        return SemanticDocument(
            id="references:semantic-consumer",
            title="References semantic consumer",
            sections=(
                DocumentSection(
                    id="authority",
                    title="Authority",
                    content=(
                        Paragraph(
                            content=(
                                Text(
                                    value=(
                                        "References retain citation authority."
                                    )
                                ),
                            )
                        ),
                    ),
                ),
            ),
        )

    def test__wire_contract__round_trips_and_matches_generated_schema(
        self,
    ) -> None:
        """Require the exact v1 profile, shape, and model-first schema.

        Notes
        -----
        Schema acceptance and round-trip equality prove representation only;
        they do not prove the truth or acceptance of authored content.
        """

        document: SemanticDocument = self._document()
        represented: object = json.loads(document.to_json())
        expected: dict[str, object] = {
            "id": "references:semantic-consumer",
            "profile_id": "projectkoios.docs.semantic-document:v1",
            "sections": [
                {
                    "bibliography": None,
                    "content": [
                        {
                            "content": [
                                {
                                    "type": "text",
                                    "value": (
                                        "References retain citation authority."
                                    ),
                                }
                            ],
                            "source_references": [],
                            "type": "paragraph",
                        }
                    ],
                    "id": "authority",
                    "source_references": [],
                    "title": "Authority",
                    "type": "document_section",
                }
            ],
            "title": "References semantic consumer",
            "type": "semantic_document",
        }

        assert represented == expected
        jsonschema.validate(
            instance=represented,
            schema=SemanticDocument.json_schema(),
        )
        assert SemanticDocument.from_json(document.to_json()) == document

    def test__renderers__derive_exact_presentations_without_mutation(
        self,
    ) -> None:
        """Require deterministic Markdown and LaTeX from one semantic value.

        Notes
        -----
        Exact text verifies the supported consumer rendering boundary. It does
        not compile LaTeX, evaluate browser presentation, or authorize output.
        """

        document: SemanticDocument = self._document()

        assert MarkdownDocumentRenderer().render(document=document) == (
            "# References semantic consumer\n\n"
            "## Authority\n\n"
            "References retain citation authority.\n"
        )
        assert LatexDocumentRenderer().render(document=document) == (
            "\\documentclass{article}\n\n"
            "\\usepackage{amsmath}\n\n"
            "\\usepackage{amsthm}\n\n"
            "\\usepackage[T1]{fontenc}\n\n"
            "\\begin{document}\n\n"
            "\\title{References semantic consumer}\n\n"
            "\\maketitle\n\n"
            "\\section{Authority}\n\n"
            "References retain citation authority.\n\n"
            "\\end{document}\n"
        )
        assert document == self._document()
