"""Consumer evidence for Ingestion's semantic-transcript output boundary.

These checks establish nominal specialization, ordered provenance, explicit
incompleteness, schema acceptance, and renderer consumption for synthetic
owner-defined evidence. They do not establish extraction accuracy or source
coverage for any real document.
"""

from __future__ import annotations

import json

import jsonschema
import pytest
from projectkoios.docs.renderers.markdown import MarkdownDocumentRenderer
from projectkoios.docs.semantic.blocks.paragraph import Paragraph
from projectkoios.docs.semantic.blocks.sections.section import DocumentSection
from projectkoios.docs.semantic.document import SemanticDocument
from projectkoios.docs.semantic.source_reference import SourceReference
from projectkoios.docs.semantic.text import Text
from projectkoios.docs.semantic.transcript import SemanticTranscript

_SOURCE_ID: str = "ingestion:source:sha256:" + "1" * 64
_TRANSCRIPT_ID: str = "ingestion:transcript:sha256:" + "2" * 64


class TestSemanticTranscriptConsumer:
    """Verify the Mothership transcript contract required by Ingestion."""

    @staticmethod
    def _source_references() -> tuple[SourceReference, SourceReference]:
        """Return two independently ordered owner-defined source spans.

        Returns
        -------
        tuple[SourceReference, SourceReference]
            Synthetic spans in the expected source reading order.
        """

        return (
            SourceReference(
                source_identity=_SOURCE_ID,
                span_id="page:1:block:1",
            ),
            SourceReference(
                source_identity=_SOURCE_ID,
                span_id="page:1:block:2",
            ),
        )

    @classmethod
    def _transcript(cls) -> SemanticTranscript:
        """Return an incomplete transcript with explicit source limitations.

        Returns
        -------
        projectkoios.docs.semantic.transcript.SemanticTranscript
            Immutable transcript whose ordering and limitation are fixed by
            this consumer test.
        """

        source_references: tuple[SourceReference, SourceReference] = (
            cls._source_references()
        )
        paragraph: Paragraph = Paragraph(
            content=(Text(value="First."), Text(value=" Second.")),
            source_references=source_references,
        )
        return SemanticTranscript(
            id="ingestion:semantic-transcript",
            title="Synthetic transcript",
            sections=(
                DocumentSection(
                    id="page-1",
                    title="Page 1",
                    content=(paragraph,),
                    source_references=source_references,
                ),
            ),
            source_identity=_SOURCE_ID,
            transcript_identity=_TRANSCRIPT_ID,
            provenance=source_references,
            source_span_ids=("page:1:block:1", "page:1:block:2"),
            complete=False,
            limitations=("One unreadable footnote.",),
        )

    def test__transcript__is_a_document_with_ordered_provenance(
        self,
    ) -> None:
        """Require nominal specialization and exact owner-defined ordering.

        Notes
        -----
        Synthetic ordering verifies representation and correlation only. It
        does not prove the ordering or completeness of an extracted document.
        """

        transcript: SemanticTranscript = self._transcript()
        represented: object = json.loads(transcript.to_json())

        assert isinstance(transcript, SemanticDocument)
        assert isinstance(represented, dict)
        assert represented["profile_id"] == (
            "projectkoios.docs.semantic-transcript:v1"
        )
        assert represented["type"] == "semantic_transcript"
        assert represented["source_identity"] == _SOURCE_ID
        assert represented["transcript_identity"] == _TRANSCRIPT_ID
        assert represented["source_span_ids"] == [
            "page:1:block:1",
            "page:1:block:2",
        ]
        assert [item["span_id"] for item in represented["provenance"]] == [
            "page:1:block:1",
            "page:1:block:2",
        ]
        assert represented["complete"] is False
        assert represented["limitations"] == ["One unreadable footnote."]
        jsonschema.validate(
            instance=represented,
            schema=SemanticTranscript.json_schema(),
        )
        assert SemanticTranscript.from_json(transcript.to_json()) == transcript

    def test__incomplete_transcript__requires_a_declared_limitation(
        self,
    ) -> None:
        """Reject an incomplete transcript that loses its diagnostic reason."""

        source_references: tuple[SourceReference, SourceReference] = (
            self._source_references()
        )

        with pytest.raises(
            expected_exception=ValueError,
            match="incomplete semantic transcript must declare limitations",
        ):
            SemanticTranscript(
                id="ingestion:semantic-transcript",
                title="Synthetic transcript",
                sections=(
                    DocumentSection(
                        id="page-1",
                        title="Page 1",
                    ),
                ),
                source_identity=_SOURCE_ID,
                transcript_identity=_TRANSCRIPT_ID,
                provenance=source_references,
                source_span_ids=("page:1:block:1", "page:1:block:2"),
                complete=False,
            )

    def test__renderer__consumes_transcript_through_document_boundary(
        self,
    ) -> None:
        """Render the specialization without changing diagnostic state."""

        transcript: SemanticTranscript = self._transcript()

        assert MarkdownDocumentRenderer().render(document=transcript) == (
            "# Synthetic transcript\n\n## Page 1\n\nFirst. Second.\n"
        )
        assert transcript.transcript_identity == _TRANSCRIPT_ID
        assert transcript.complete is False
        assert transcript.limitations == ("One unreadable footnote.",)
