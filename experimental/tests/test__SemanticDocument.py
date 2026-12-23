"""Conformance tests for the local semantic-document prototype."""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import jsonschema
import pytest
from projectkoios.docs.base.abc_document import AbcDocument
from projectkoios.docs.base.record import AbcRecord
from projectkoios.docs.semantic.architectures.documents.document import (
    ArchitectureDocument,
)
from projectkoios.docs.semantic.architectures.status import ArchitectureStatus
from projectkoios.docs.semantic.architectures.trees.node import ArchitectureNode
from projectkoios.docs.semantic.architectures.trees.tree import ArchitectureTree
from projectkoios.docs.semantic.bibliographies.bibliography import Bibliography
from projectkoios.docs.semantic.bibliographies.candidate import (
    CandidateBibliography,
)
from projectkoios.docs.semantic.bibliographies.entry import BibliographyEntry
from projectkoios.docs.semantic.bibliographies.field import BibliographyField
from projectkoios.docs.semantic.bibliographies.renderers.candidate import (
    CandidateBibliographyRenderer,
)
from projectkoios.docs.semantic.bibliographies.renderers.renderer import (
    BibliographyRenderer,
)
from projectkoios.docs.semantic.bibliographies.type import BibliographyEntryType
from projectkoios.docs.semantic.citation import Citation
from projectkoios.docs.semantic.citation_item import CitationItem
from projectkoios.docs.semantic.citation_locator import CitationLocator
from projectkoios.docs.semantic.display_math import DisplayMath
from projectkoios.docs.semantic.documents.bibliographies.aggregator import (
    BibliographyAggregator,
)
from projectkoios.docs.semantic.documents.blocks.code import CodeBlock
from projectkoios.docs.semantic.documents.diagrams.diagram import (
    Diagram,
    DiagramNotation,
)
from projectkoios.docs.semantic.documents.document import Document
from projectkoios.docs.semantic.documents.lists.bulleted import BulletedList
from projectkoios.docs.semantic.documents.lists.numbered import NumberedList
from projectkoios.docs.semantic.documents.renderers.markdown import (
    MarkdownDocumentRenderer,
)
from projectkoios.docs.semantic.documents.renderers.type import (
    DocumentRendererType,
)
from projectkoios.docs.semantic.documents.sections.base import (
    AbcDocumentSection,
)
from projectkoios.docs.semantic.documents.sections.section import (
    DocumentSection,
)
from projectkoios.docs.semantic.documents.tables.table import Table, TableRow
from projectkoios.docs.semantic.inline_math import InlineMath
from projectkoios.docs.semantic.math_notation import MathNotation
from projectkoios.docs.semantic.paragraph import Paragraph
from projectkoios.docs.semantic.policies.documents.document import (
    PolicyDocument,
)
from projectkoios.docs.semantic.policies.status import PolicyStatus
from projectkoios.docs.semantic.proofs.proof import Proof
from projectkoios.docs.semantic.record import AbcSemanticRecord
from projectkoios.docs.semantic.research.docs.report import ResearchReport
from projectkoios.docs.semantic.source_reference import SourceReference
from projectkoios.docs.semantic.tasks.definitions.development import (
    DevelopmentTask,
)
from projectkoios.docs.semantic.tasks.documents.document import TaskDocument
from projectkoios.docs.semantic.tasks.graphs.decomposition import (
    TaskDecompositionEdge,
)
from projectkoios.docs.semantic.tasks.graphs.dependency import (
    TaskDependencyEdge,
)
from projectkoios.docs.semantic.tasks.sources.binding import TaskSourceBinding
from projectkoios.docs.semantic.tasks.sources.material import TaskSourceMaterial
from projectkoios.docs.semantic.tasks.sources.role import TaskSourceRole
from projectkoios.docs.semantic.tasks.status import (
    TaskDocumentStatus,
    TaskEstimatedSize,
)
from projectkoios.docs.semantic.text import Text

_SPEC_ROOT = (
    Path(__file__).resolve().parents[1] / "projectkoios/docs/specs/json"
)
_REFERENCE_ID = "reference:sha256:" + "1" * 64
_SOURCE_ID = "source-document:sha256:" + "2" * 64


def source_reference() -> SourceReference:
    return SourceReference(
        id=_SOURCE_ID,
        span_id="reference-evidence-span:sha256:" + "3" * 64,
    )


def research_document() -> ResearchReport:
    source = source_reference()
    citation = Citation(
        items=(
            CitationItem(
                reference_id=_REFERENCE_ID,
                locator=CitationLocator(kind="page", value="42"),
            ),
        ),
        source_references=(source,),
    )
    paragraph = Paragraph(
        content=(
            Text(value="The bound follows from "),
            citation,
            InlineMath(
                expression=r"A^*A",
                notation=MathNotation.LATEX,
                profile_id="projectkoios-math-latex-v1",
                source_references=(source,),
            ),
        ),
        source_references=(source,),
    )
    equation = DisplayMath(
        expression=r"\sum_i |\lambda_i-\mu_i|^2 \leq \lVert A-B\rVert_F^2",
        notation=MathNotation.LATEX,
        profile_id="projectkoios-math-latex-v1",
        label="hoffman-wielandt-bound",
        source_references=(source,),
    )
    proof = Proof(
        id="hoffman-wielandt-proof",
        content=(paragraph, equation),
        source_references=(source,),
    )
    bibliography = Bibliography(
        entries=(
            BibliographyEntry(
                id=_REFERENCE_ID,
                citekey="Higham1950",
                entry_type=BibliographyEntryType.ARTICLE,
                fields=(
                    BibliographyField(name="author", value="Higham, N. J."),
                    BibliographyField(name="title", value="A matrix result"),
                    BibliographyField(name="year", value="1950"),
                ),
            ),
        )
    )
    return ResearchReport(
        id="projectkoios.research.hoffman-wielandt",
        title="Semantic document fixture",
        sections=(
            DocumentSection(
                id="result",
                title="Result",
                content=(paragraph, proof),
                bibliography=bibliography,
                source_references=(source,),
            ),
        ),
    )


def architecture_document() -> ArchitectureDocument:
    return ArchitectureDocument(
        id="projectkoios.architecture.semantic-documents",
        title="Semantic architecture fixture",
        sections=(
            DocumentSection(
                id="boundary",
                title="Boundary",
                content=(
                    DocumentSection(
                        id="serialization",
                        title="Serialization",
                    ),
                ),
            ),
        ),
        architecture_version="1.0",
        status=ArchitectureStatus.DRAFT,
    )


def policy_document() -> PolicyDocument:
    return PolicyDocument(
        id="projectkoios.policy.semantic-documents",
        title="Semantic policy fixture",
        sections=(DocumentSection(id="rule", title="Rule"),),
        policy_version="1.0",
        status=PolicyStatus.PROPOSED,
    )


def _task_records(
    *,
    cyclic_dependencies: bool = False,
) -> tuple[AbcSemanticRecord, ...]:
    source = TaskSourceMaterial(
        source_id="semantic-document-requirements",
        role=TaskSourceRole.REQUIREMENTS_SOURCE,
        repository_path="docs/requirements/semantic-documents.md",
        sha256="4" * 64,
        byte_count=1024,
    )
    binding = TaskSourceBinding(
        source_id=source.source_id,
        source_label="Semantic document requirements",
    )
    root = DevelopmentTask(
        task_id="semantic-document-prototype",
        title="Mature the semantic document prototype",
        objective="Produce a verified semantic-document contract.",
        inputs=("requirements",),
        outputs=("verified-contract",),
        changes=("Coordinate the bounded prototype tasks.",),
        acceptance=("The child outcomes compose into the contract.",),
        non_goals=("Publishing the prototype.",),
        value="semantic-contract",
        estimated_size=TaskEstimatedSize.MEDIUM,
        source_bindings=(binding,),
    )
    define = DevelopmentTask(
        task_id="define-schema",
        title="Define the semantic schema",
        objective="Define authoritative profile data objects.",
        inputs=("requirements", "verification"),
        outputs=("schema",),
        changes=("Add profile records.",),
        acceptance=("Generated schema validates.",),
        non_goals=("Publishing the prototype.",),
        value="semantic-contract",
        estimated_size=TaskEstimatedSize.SMALL,
        source_bindings=(binding,),
    )
    verify = DevelopmentTask(
        task_id="verify-schema",
        title="Verify the semantic schema",
        objective="Run deterministic profile conformance checks.",
        inputs=("schema",),
        outputs=("verification",),
        changes=("Add conformance tests.",),
        acceptance=("All profile gates pass.",),
        non_goals=("Authorizing migration.",),
        value="schema-verification",
        estimated_size=TaskEstimatedSize.SMALL,
        source_bindings=(binding,),
    )
    dependencies: tuple[TaskDependencyEdge, ...] = (
        TaskDependencyEdge(
            prerequisite_task_id=define.task_id,
            prerequisite_output="schema",
            dependent_task_id=verify.task_id,
            dependent_input="schema",
            rationale="Verification consumes the generated schema.",
        ),
    )
    if cyclic_dependencies:
        dependencies += (
            TaskDependencyEdge(
                prerequisite_task_id=verify.task_id,
                prerequisite_output="verification",
                dependent_task_id=define.task_id,
                dependent_input="verification",
                rationale="This deliberately creates a cycle.",
            ),
        )
    return (
        source,
        root,
        define,
        verify,
        TaskDecompositionEdge(
            parent_task_id=root.task_id,
            child_task_id=define.task_id,
            contribution="Defines the contract.",
        ),
        TaskDecompositionEdge(
            parent_task_id=root.task_id,
            child_task_id=verify.task_id,
            contribution="Verifies the contract.",
        ),
        *dependencies,
    )


def task_document(*, cyclic_dependencies: bool = False) -> TaskDocument:
    return TaskDocument(
        id="projectkoios.tasks.semantic-documents",
        title="Semantic document prototype tasks",
        sections=(
            DocumentSection(
                id="tasks",
                title="Tasks",
                content=_task_records(
                    cyclic_dependencies=cyclic_dependencies,
                ),
            ),
        ),
        document_version="1.0",
        status=TaskDocumentStatus.DRAFT,
    )


def _schema_path(document_type: type[Document]) -> Path:
    family = document_type.SCHEMA_ID.removeprefix("projectkoios.docs.")
    major_version = document_type.SCHEMA_VERSION.split(".", 1)[0]
    return _SPEC_ROOT / family / "schema" / f"v{major_version}" / "schema.json"


def test__semantic_document__uses_concrete_recursive_base() -> None:
    assert issubclass(Document, AbcDocument)
    assert issubclass(Document, AbcSemanticRecord)
    assert issubclass(DocumentSection, AbcDocumentSection)
    assert issubclass(Bibliography, AbcSemanticRecord)
    assert not issubclass(Bibliography, AbcDocumentSection)
    assert not inspect.isabstract(Document)
    assert not inspect.isabstract(ArchitectureDocument)
    assert not inspect.isabstract(PolicyDocument)
    assert not inspect.isabstract(ResearchReport)
    assert not inspect.isabstract(TaskDocument)
    assert inspect.isabstract(AbcRecord)
    assert inspect.isabstract(AbcDocument)
    assert inspect.isabstract(AbcSemanticRecord)
    assert inspect.isabstract(AbcDocumentSection)


@pytest.mark.parametrize(
    "value",
    (
        Document(
            id="projectkoios.docs.example",
            title="Example",
            sections=(DocumentSection(id="body", title="Body"),),
        ),
        architecture_document(),
        policy_document(),
        research_document(),
        task_document(),
    ),
)
def test__semantic_document__uses_projectkoios_typed_serialization(
    value: Document,
) -> None:
    wire = value.to_json()
    represented = json.loads(wire)
    document_type = type(value)

    assert represented["profile_id"] == document_type.document_profile()
    assert represented["sections"]["__projectkoios_type__"] == "tuple"
    assert document_type.from_mapping(value.to_dict()) == value
    assert document_type.from_json(wire) == value
    assert value.to_json() == wire


@pytest.mark.parametrize(
    ("value", "document_type"),
    (
        (architecture_document(), ArchitectureDocument),
        (policy_document(), PolicyDocument),
        (research_document(), ResearchReport),
        (task_document(), TaskDocument),
    ),
)
def test__semantic_document__generates_its_exact_json_schema(
    value: Document,
    document_type: type[Document],
) -> None:
    schema = document_type.json_schema()
    wire_value = json.loads(value.to_json())

    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(wire_value, schema)
    expected = (
        json.dumps(schema, allow_nan=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    assert expected == _schema_path(document_type).read_bytes()
    assert schema["$id"].endswith(
        f"/{document_type.SCHEMA_ID.removeprefix('projectkoios.docs.')}/"
        "schema/v1/schema.json"
    )


def test__semantic_document_schema__rejects_unknown_and_blank_fields() -> None:
    schema = ResearchReport.json_schema()
    wire_value = json.loads(research_document().to_json())
    wire_value["unexpected"] = True

    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(wire_value, schema)

    wire_value.pop("unexpected")
    wire_value["title"] = "   "
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(wire_value, schema)


def test__semantic_document__owns_semantics_not_rendering() -> None:
    value = research_document()

    assert not hasattr(value, "to_md")
    assert not hasattr(value, "to_tex")
    assert DocumentRendererType.MARKDOWN.to_wire() == "markdown"
    assert DocumentRendererType.LATEX.to_wire() == "latex"
    assert DocumentRendererType.WEB.to_wire() == "web"


def test__semantic_document__rejects_invalid_citation_identity_repetition() -> (
    None
):
    item = CitationItem(reference_id=_REFERENCE_ID)

    with pytest.raises(ValueError, match="must be unique"):
        Citation(items=(item, item))


def test__task_document__rejects_dependency_cycles() -> None:
    with pytest.raises(ValueError, match="dependency graph must be acyclic"):
        task_document(cyclic_dependencies=True)


def test__architecture_tree__round_trips_recursive_nodes() -> None:
    tree = ArchitectureTree(
        id="projectkoios.architecture.tree",
        root=ArchitectureNode(
            id="projectkoios.architecture.root",
            nodes=(ArchitectureNode(id="projectkoios.architecture.child"),),
        ),
    )

    assert ArchitectureTree.from_json(tree.to_json()) == tree


def test__architecture_tree__rejects_duplicate_document_ids() -> None:
    with pytest.raises(ValueError, match="must be unique"):
        ArchitectureTree(
            id="projectkoios.architecture.tree",
            root=ArchitectureNode(
                id="duplicate",
                nodes=(ArchitectureNode(id="duplicate"),),
            ),
        )


def test__document_content_vocabulary__round_trips() -> None:
    paragraph = Paragraph(content=(Text(value="One item"),))
    document = Document(
        id="projectkoios.docs.content-vocabulary",
        title="Content vocabulary",
        sections=(
            DocumentSection(
                id="content",
                title="Content",
                content=(
                    BulletedList(items=(paragraph,)),
                    NumberedList(items=(paragraph,)),
                    Table(
                        columns=("Name", "Value"),
                        rows=(TableRow(cells=("alpha", "one")),),
                    ),
                    CodeBlock(source="print('hello')", language="python"),
                    Diagram(
                        source="graph TD; A-->B",
                        notation=DiagramNotation.MERMAID,
                    ),
                ),
            ),
        ),
    )

    assert Document.from_json(document.to_json()) == document
    jsonschema.validate(json.loads(document.to_json()), Document.json_schema())


def test__bibliography_aggregator__deduplicates_recursive_references() -> None:
    def entry(identity: str) -> BibliographyEntry:
        return BibliographyEntry(
            id=f"reference-{identity}",
            citekey=identity,
            entry_type=BibliographyEntryType.MISC,
            fields=(BibliographyField(name="title", value=identity),),
        )

    entry_a = entry("a")
    entry_b = entry("b")
    entry_c = entry("c")
    first = Bibliography(entries=(entry_a, entry_b))
    second = Bibliography(entries=(entry_b, entry_c))
    document = Document(
        id="projectkoios.docs.bibliography-aggregation",
        title="Bibliography aggregation",
        sections=(
            DocumentSection(
                id="first",
                title="First",
                bibliography=first,
                content=(
                    DocumentSection(
                        id="second",
                        title="Second",
                        bibliography=second,
                    ),
                ),
            ),
        ),
    )

    aggregated = BibliographyAggregator.aggregate(document)

    assert aggregated.entries == (entry_a, entry_b, entry_c)
    assert aggregated["b"] == entry_b


def test__bibliography_renderer__supports_candidate_specialization() -> None:
    entry = BibliographyEntry(
        id="reference:one",
        citekey="Example2026",
        entry_type=BibliographyEntryType.ARTICLE,
        fields=(BibliographyField(name="title", value="An {example}"),),
    )
    bibliography = Bibliography(entries=(entry,))
    candidate = CandidateBibliography(entries=(entry,))

    assert BibliographyRenderer().render(bibliography) == (
        "@article{Example2026,\n  title = {An \\{example\\}}\n}\n"
    )
    assert CandidateBibliographyRenderer().render(candidate) == (
        BibliographyRenderer().render(candidate)
    )
    with pytest.raises(TypeError, match="CandidateBibliography"):
        CandidateBibliographyRenderer().render(bibliography)


def test__markdown_renderer__renders_citations_math_and_bibliography() -> None:
    renderer = MarkdownDocumentRenderer(
        bibliography_entries={_REFERENCE_ID: "Higham, N. J. A matrix result."},
    )

    rendered = renderer.render(research_document())

    assert renderer.renderer_type() is DocumentRendererType.MARKDOWN
    assert "[^Higham1950:page:42]" in rendered
    assert (
        "[^Higham1950:page:42]: Higham, N. J. A matrix result.; page 42"
        in rendered
    )
    assert "[^Higham1950]: Higham, N. J. A matrix result." in rendered
    assert "$$\n\\sum_i" in rendered
