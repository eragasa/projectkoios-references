"""Authoritative Tasks semantic-document profile."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar

from ...documents.document import Document
from ...documents.sections.section import DocumentSection
from ...record import AbcSemanticRecord
from ..definitions.development import DevelopmentTask
from ..graphs.decomposition import TaskDecompositionEdge
from ..graphs.dependency import TaskDependencyEdge
from ..sources.material import TaskSourceMaterial
from ..status import TaskDocumentStatus

_DOCUMENT_ID_PATTERN = re.compile(
    r"^projectkoios\.tasks\.[a-z][a-z0-9]*(?:[.-][a-z0-9]+)*$"
)


@dataclass(frozen=True, slots=True, kw_only=True)
class TaskDocument(Document):
    """Represent one authoritative non-executable development-task graph."""

    SCHEMA_ID: ClassVar[str] = "projectkoios.docs.tasks"
    SCHEMA_VERSION: ClassVar[str] = "1.0"
    PROFILE_ID: ClassVar[str] = "projectkoios.docs.tasks:v1"

    id: str = field(
        metadata={
            "json_schema": {
                "pattern": (
                    "^projectkoios\\.tasks\\.[a-z][a-z0-9]*(?:[.-][a-z0-9]+)*$"
                ),
                "maxLength": 512,
            }
        }
    )
    document_version: str = field(
        metadata={"json_schema": {"minLength": 1, "maxLength": 128}}
    )
    status: TaskDocumentStatus

    @classmethod
    def document_profile(cls) -> str:
        return cls.PROFILE_ID

    def __post_init__(self) -> None:
        super().__post_init__()
        if _DOCUMENT_ID_PATTERN.fullmatch(self.id) is None:
            raise ValueError("id must be a semantic Tasks document ID")
        self._validate_text(
            self.document_version,
            name="document_version",
            maximum=128,
        )
        if type(self.status) is not TaskDocumentStatus:
            raise TypeError("status must be a TaskDocumentStatus")
        self._validate_graph()

    def _validate_graph(self) -> None:
        content = tuple(self._walk_content())
        sources = tuple(
            item for item in content if type(item) is TaskSourceMaterial
        )
        tasks = tuple(item for item in content if type(item) is DevelopmentTask)
        decomposition_edges = tuple(
            item for item in content if type(item) is TaskDecompositionEdge
        )
        dependency_edges = tuple(
            item for item in content if type(item) is TaskDependencyEdge
        )
        if not sources:
            raise ValueError("task document must contain source material")
        if not tasks:
            raise ValueError("task document must contain development tasks")
        source_ids = tuple(source.source_id for source in sources)
        task_ids = tuple(task.task_id for task in tasks)
        if len(set(source_ids)) != len(source_ids):
            raise ValueError("task source_ids must be unique")
        if len(set(task_ids)) != len(task_ids):
            raise ValueError("task_ids must be unique")
        source_id_set = set(source_ids)
        task_by_id = {task.task_id: task for task in tasks}
        for task in tasks:
            if any(
                binding.source_id not in source_id_set
                for binding in task.source_bindings
            ):
                raise ValueError(
                    "task source binding must resolve to source material"
                )
        self._validate_decomposition(
            task_ids=set(task_ids),
            edges=decomposition_edges,
        )
        self._validate_dependencies(
            task_by_id=task_by_id,
            edges=dependency_edges,
        )

    def _walk_content(self) -> Iterator[AbcSemanticRecord]:
        pending = [
            section
            for section in reversed(self.sections)
            if type(section) is DocumentSection
        ]
        while pending:
            section = pending.pop()
            for item in section.content:
                if type(item) is DocumentSection:
                    pending.append(item)
                else:
                    yield item

    def _validate_decomposition(
        self,
        *,
        task_ids: set[str],
        edges: tuple[TaskDecompositionEdge, ...],
    ) -> None:
        pairs: list[tuple[str, str]] = []
        for edge in edges:
            pair = (edge.parent_task_id, edge.child_task_id)
            if pair[0] not in task_ids or pair[1] not in task_ids:
                raise ValueError(
                    "decomposition endpoints must resolve to tasks"
                )
            pairs.append(pair)
        if len(set(pairs)) != len(pairs):
            raise ValueError("decomposition endpoint pairs must be unique")
        self._validate_acyclic(edges=tuple(pairs), name="decomposition")
        child_ids = {child_id for _, child_id in pairs}
        root_ids = task_ids - child_ids
        if len(root_ids) != 1:
            raise ValueError("decomposition must contain exactly one root task")
        root_id = next(iter(root_ids))
        children_by_parent: dict[str, set[str]] = {}
        for parent_id, child_id in pairs:
            children_by_parent.setdefault(parent_id, set()).add(child_id)
        if any(len(children) < 2 for children in children_by_parent.values()):
            raise ValueError(
                "each decomposed task must have at least two children"
            )
        reachable_ids = {root_id}
        pending_ids = [root_id]
        while pending_ids:
            parent_id = pending_ids.pop()
            for child_id in children_by_parent.get(parent_id, set()):
                if child_id not in reachable_ids:
                    reachable_ids.add(child_id)
                    pending_ids.append(child_id)
        if reachable_ids != task_ids:
            raise ValueError("every task must be reachable from the root task")

    def _validate_dependencies(
        self,
        *,
        task_by_id: dict[str, DevelopmentTask],
        edges: tuple[TaskDependencyEdge, ...],
    ) -> None:
        pairs: list[tuple[str, str]] = []
        for edge in edges:
            prerequisite = task_by_id.get(edge.prerequisite_task_id)
            dependent = task_by_id.get(edge.dependent_task_id)
            if prerequisite is None or dependent is None:
                raise ValueError("dependency endpoints must resolve to tasks")
            if edge.prerequisite_output not in prerequisite.outputs:
                raise ValueError(
                    "dependency prerequisite_output must match task outputs"
                )
            if edge.dependent_input not in dependent.inputs:
                raise ValueError(
                    "dependency dependent_input must match task inputs"
                )
            pairs.append((edge.prerequisite_task_id, edge.dependent_task_id))
        if len(set(pairs)) != len(pairs):
            raise ValueError("dependency endpoint pairs must be unique")
        self._validate_acyclic(edges=tuple(pairs), name="dependency")

    @staticmethod
    def _validate_acyclic(
        *,
        edges: tuple[tuple[str, str], ...],
        name: str,
    ) -> None:
        children: dict[str, set[str]] = {}
        nodes: set[str] = set()
        for parent_id, child_id in edges:
            children.setdefault(parent_id, set()).add(child_id)
            nodes.update((parent_id, child_id))
        permanent: set[str] = set()
        temporary: set[str] = set()

        def visit(node: str) -> None:
            if node in permanent:
                return
            if node in temporary:
                raise ValueError(f"{name} graph must be acyclic")
            temporary.add(node)
            for child in children.get(node, set()):
                visit(child)
            temporary.remove(node)
            permanent.add(node)

        for node in nodes:
            visit(node)
