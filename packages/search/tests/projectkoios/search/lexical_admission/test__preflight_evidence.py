"""Check ownership of the lexical preflight wire record.

These ordinary software tests exercise a synthetic caption and an empty
in-memory index. They establish neither publication freshness nor permission
to activate a real corpus.
"""

from __future__ import annotations

import contextlib
import dataclasses
import pathlib
from collections.abc import MutableMapping
from typing import cast

import mongomock
import projectkoios.indexing.mongodb_page_projection_lexical as mongo
import projectkoios.search.lexical_admission.contract as contract
import projectkoios.search.lexical_admission.workflow as workflow
import pymongo.database as database
import pytest

import scripts.lexical_admission.output as output


class TestPreflightEvidence:
    """Trace a trusted document through public preflight and wire emission.

    The independently assembled fixture fixes the absent pointer, one caption,
    two terms and the index identities from a separate projector-only stage.
    Its ID covers the sorted UTF-8 fields without the ID or line terminator.
    No report implementation produced the expected line.
    """

    def _observe(
        self,
        *,
        pins: contract.AdmissionArguments,
        document: contract.LoadedDocument,
    ) -> dict[str, object]:
        """Run one preflight against a fresh, indexed but empty mock store.

        Parameters
        ----------
        pins
            Synthetic publication and enrichment labels for the report.
        document
            Already loaded caption; disk validation is outside this test.

        Returns
        -------
        dict
            Public preflight result after the mock client has closed.
        """
        target: contract.AdmissionTarget = contract.AdmissionTarget(
            database_name="lexical_fixture",
            storage_target_id="projectkoios.search.mongodb.development",
            capability_id="fixture-capability",
        )
        client: mongomock.MongoClient[mongo.MongoDocument] = (
            mongomock.MongoClient()
        )
        with contextlib.closing(thing=client):
            store: database.Database[mongo.MongoDocument] = client[
                target.database_name
            ]
            mongo.MongoPageProjectionLexicalProjector(
                database=store, storage_target_id=target.storage_target_id
            ).ensure_indexes()
            return workflow.run_preflight(
                arguments=pins,
                load=lambda: document,
                database=contextlib.nullcontext(enter_result=store),
                target=target,
            )

    def test__construction__retained_input__cannot_rewrite_counts(
        self, *, lexical_document: contract.LoadedDocument
    ) -> None:
        """Replace a caller's count map after construction, before preflight.

        The one caption must survive replacement of the entire input. This
        tests ownership, not whether a loader originally counted correctly.

        Parameters
        ----------
        lexical_document
            Caption whose counts are supplied from caller-owned storage.
        """
        counts: dict[str, int] = {"figure_caption": 1}
        document: contract.LoadedDocument = dataclasses.replace(
            lexical_document, style_counts=counts
        )
        counts.clear()
        counts["paragraph"] = 99
        assert document.style_counts == {"figure_caption": 1}

    def test__style_counts__item_assignment__is_rejected(
        self, *, lexical_document: contract.LoadedDocument
    ) -> None:
        """Require item assignment to fail, not just field reassignment.

        A frozen outer dataclass alone cannot protect a nested dictionary.
        This probes the public mapping protocol, not its concrete type.

        Parameters
        ----------
        lexical_document
            Trusted document retained by its caller.
        """
        # Deliberately violate the static interface as an untyped caller
        # could. The cast performs no conversion or copy of the real mapping.
        with pytest.raises(expected_exception=TypeError):
            cast(MutableMapping[str, int], lexical_document.style_counts)[
                "paragraph"
            ] = 99
        assert lexical_document.style_counts == {"figure_caption": 1}

    def test__preflight__caller_mutation__preserves_verified_line(
        self,
        *,
        lexical_document: contract.LoadedDocument,
        lexical_arguments: contract.AdmissionArguments,
        repository_root: pathlib.Path,
        capfdbinary: pytest.CaptureFixture[bytes],
    ) -> None:
        """Change a retained map after preflight, then emit the same result.

        Both the independently pinned identity and every output byte must
        still describe the caption, including the single trailing LF. This
        does not certify arbitrary records supplied directly to the emitter.

        Parameters
        ----------
        lexical_document
            One selected figure caption, not live evidence.
        lexical_arguments
            Input identities observed by the workflow.
        repository_root
            Active Search checkout containing the independent JSON line.
        capfdbinary
            Observe stdout without newline translation and require quiet stderr.
        """
        counts: dict[str, int] = {"figure_caption": 1}
        document: contract.LoadedDocument = dataclasses.replace(
            lexical_document, style_counts=counts
        )
        result: dict[str, object] = self._observe(
            pins=lexical_arguments, document=document
        )
        counts.clear()
        counts["paragraph"] = 99
        assert result["preflight_id"] == (
            "page-projection-lexical-admission-preflight:sha256:"
            "2bb7c110d24d5c8e1d6517b963a46910afe9e16f78402bc11bbfc55edd5af99c"
        )
        expected: bytes = (
            repository_root / "tests/resources/lexical_admission/preflight.json"
        ).read_bytes()
        output.emit_success(record=result, phase="read-only-preflight")
        assert capfdbinary.readouterr() == (expected, b"")

    def test__preflight__report_edit__isolates_document_and_other_runs(
        self,
        *,
        lexical_document: contract.LoadedDocument,
        lexical_arguments: contract.AdmissionArguments,
    ) -> None:
        """Edit one wire dictionary after observing the same document twice.

        A consumer may mutate its plain JSON object. Neither the trusted
        caption nor another observation may change. The edited copy itself
        is no longer evidence of its original ID.

        Parameters
        ----------
        lexical_document
            Same input retained across both observations.
        lexical_arguments
            Same operator labels so neither run has different semantics.
        """
        first: dict[str, object] = self._observe(
            pins=lexical_arguments, document=lexical_document
        )
        second: dict[str, object] = self._observe(
            pins=lexical_arguments, document=lexical_document
        )
        assert first == second
        assert first is not second
        counts: object = first["document_style_counts"]
        assert type(counts) is dict
        counts.clear()
        counts["paragraph"] = 99
        assert second["document_style_counts"] == {"figure_caption": 1}
        assert lexical_document.style_counts == {"figure_caption": 1}
