from __future__ import annotations

from hashlib import sha256
from pathlib import Path

import pytest
from projectkoios.references.filesystem.limit.error import FilesystemLimitError
from projectkoios.references.filesystem.observation.error import (
    FilesystemObservationError,
)
from projectkoios.references.filesystem.path.error import FilesystemPathError
from projectkoios.references.filesystem.root.capability import AuthorizedRoot
from projectkoios.references.filesystem.root.preflight.storage import (
    RootStorageClass,
)
from projectkoios.references.reading_artifacts import (
    ReadingArtifactObservationRequest,
    ReadingArtifactObservationResult,
    ReadingArtifactObserver,
)

_KEY = "Example2024.v2"
_VERSION = "arXiv:2401.01234v2"
_PDF_SHA = sha256(b"synthetic pdf").hexdigest()
_NOTE_PATH = "reading/note.md"
_TRANSCRIPT_PATH = "reading/transcripts/transcript.md"


def _markdown(digest_field: str, body: str = "# Sample note\n") -> bytes:
    return (
        f'---\ncitekey: {_KEY}\nsource_version: "{_VERSION}"\n'
        f"{digest_field}: '{_PDF_SHA}'\n---\n{body}"
    ).encode()


@pytest.fixture
def root(tmp_path: Path) -> AuthorizedRoot:
    return AuthorizedRoot.existing(
        tmp_path,
        label="Test vault",
        root_alias="test-vault",
        storage_class=RootStorageClass.LOCAL,
    )


def _put(root: AuthorizedRoot, path: str, data: bytes) -> Path:
    target = root.path / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def _observe(
    root: AuthorizedRoot,
    *,
    note_path: str = _NOTE_PATH,
    transcript_path: str = _TRANSCRIPT_PATH,
    root_alias: str = "test-vault",
) -> ReadingArtifactObservationResult:
    observer = ReadingArtifactObserver(root=root.observation)
    return observer.action(
        request=ReadingArtifactObservationRequest(
            root_alias=root_alias,
            note_path=note_path,
            transcript_path=transcript_path,
            working_citekey=_KEY,
            source_version=_VERSION,
            source_pdf_sha256=_PDF_SHA,
        )
    )


def test_observes_bytes_and_existing_anchors(root: AuthorizedRoot) -> None:
    note = _markdown("pdf_sha256")
    transcript = _markdown(
        "source_sha256",
        '<a id="source-page-1"></a>\n## Page 1\n\n'
        '<a id="source-page-2"></a>\n## Page 2\n',
    ).replace(b"\n", b"\r\n")
    note_file = _put(root, _NOTE_PATH, note)
    transcript_file = _put(root, _TRANSCRIPT_PATH, transcript)

    observed = _observe(root)
    assert observed == _observe(root)
    assert observed.request == ReadingArtifactObservationRequest(
        root_alias="test-vault",
        note_path=_NOTE_PATH,
        transcript_path=_TRANSCRIPT_PATH,
        working_citekey=_KEY,
        source_version=_VERSION,
        source_pdf_sha256=_PDF_SHA,
    )
    assert observed.note.relative_path == _NOTE_PATH
    assert observed.note.status == "observed"
    assert observed.note.sha256 == sha256(note).hexdigest()
    assert observed.transcript.relative_path == _TRANSCRIPT_PATH
    assert observed.transcript.status == "observed"
    assert observed.transcript.sha256 == sha256(transcript).hexdigest()
    assert observed.transcript_page_anchors == (
        "source-page-1",
        "source-page-2",
    )
    assert note_file.read_bytes() == note
    assert transcript_file.read_bytes() == transcript


@pytest.mark.parametrize("missing", ["note", "transcript", "both"])
def test_reports_missing_without_inventing_a_digest(
    root: AuthorizedRoot, missing: str
) -> None:
    if missing == "transcript":
        _put(root, _NOTE_PATH, _markdown("pdf_sha256"))
    if missing == "note":
        _put(
            root,
            _TRANSCRIPT_PATH,
            _markdown("source_sha256", '<a id="source-page-1"></a>\n'),
        )
    observed = _observe(root)
    for kind, artifact in (
        ("note", observed.note),
        ("transcript", observed.transcript),
    ):
        if missing in {kind, "both"}:
            assert artifact.status == "missing"
            assert artifact.sha256 is None
        else:
            assert artifact.status == "observed"
    if missing != "note":
        assert observed.transcript_page_anchors == ()


@pytest.mark.parametrize("unsafe", ["/outside.md", "../outside.md", "a/./x.md"])
def test_rejects_unsafe_paths(root: AuthorizedRoot, unsafe: str) -> None:
    with pytest.raises(FilesystemPathError, match="transcript_path"):
        _observe(root, transcript_path=unsafe)


def test_rejects_request_for_a_different_root(root: AuthorizedRoot) -> None:
    with pytest.raises(ValueError, match="does not match the bound root"):
        _observe(root, root_alias="other-vault")


def test_symlink_is_not_a_missing_artifact(root: AuthorizedRoot) -> None:
    target = _put(root, "other.md", _markdown("source_sha256"))
    link = root.path / _TRANSCRIPT_PATH
    link.parent.mkdir(parents=True)
    link.symlink_to(target)
    with pytest.raises(FilesystemObservationError, match="symlink"):
        _observe(root)


@pytest.mark.parametrize(
    ("field", "old", "new"),
    [
        ("citekey", _KEY, "Other2024"),
        ("source_version", _VERSION, "arXiv:2401.01234v1"),
        ("source_sha256", _PDF_SHA, "f" * 64),
        (
            "source_version",
            f'"{_VERSION}"',
            f'"{_VERSION}"\nsource_version: v1',
        ),
    ],
)
def test_rejects_conflicting_source_declarations(
    root: AuthorizedRoot, field: str, old: str, new: str
) -> None:
    transcript = _markdown("source_sha256", '<a id="source-page-1"></a>\n')
    _put(root, _TRANSCRIPT_PATH, transcript.replace(old.encode(), new.encode()))
    with pytest.raises(ValueError, match=field):
        _observe(root)


@pytest.mark.parametrize(
    "quoted_key",
    ['"source_version"', "'source_version'", r'"source\u005fversion"'],
)
def test_rejects_quoted_keys_that_could_override_source_version(
    root: AuthorizedRoot, quoted_key: str
) -> None:
    transcript = _markdown("source_sha256", '<a id="source-page-1"></a>\n')
    conflicting = transcript.replace(
        b"\n---\n", f"\n{quoted_key}: arXiv:2401.01234v1\n---\n".encode()
    )
    _put(root, _TRANSCRIPT_PATH, conflicting)
    with pytest.raises(ValueError, match="flat, unquoted keys"):
        _observe(root)


def test_rejects_mismatched_note_pdf(root: AuthorizedRoot) -> None:
    note = _markdown("pdf_sha256").replace(_PDF_SHA.encode(), b"f" * 64)
    _put(root, _NOTE_PATH, note)
    with pytest.raises(ValueError, match="pdf_sha256"):
        _observe(root)


@pytest.mark.parametrize("markers", ["", '<a id="source-page-1"></a>\n' * 2])
def test_does_not_infer_or_disambiguate_anchors(
    root: AuthorizedRoot, markers: str
) -> None:
    _put(root, _TRANSCRIPT_PATH, _markdown("source_sha256", markers))
    with pytest.raises(ValueError, match="unique source-page markers"):
        _observe(root)


@pytest.mark.parametrize(
    ("opening", "closing"),
    [
        pytest.param("```html\n", "```\n", id="backtick-fence"),
        pytest.param("  ~~~~html\n~~~\n", "  ~~~~\n", id="tilde-fence"),
        pytest.param("<!--\n```html\n", "-->\n", id="html-comment"),
        pytest.param("Text <!--\n", "-->\n", id="inline-open-comment"),
    ],
)
def test_ignores_hidden_page_markers(
    root: AuthorizedRoot, opening: str, closing: str
) -> None:
    hidden = opening + '<a id="source-page-1"></a>\n' + closing
    _put(root, _TRANSCRIPT_PATH, _markdown("source_sha256", hidden))
    with pytest.raises(ValueError, match="unique source-page markers"):
        _observe(root)

    visible = hidden + '\n<a id="source-page-1"></a>\n'
    _put(root, _TRANSCRIPT_PATH, _markdown("source_sha256", visible))
    assert _observe(root).transcript_page_anchors == ("source-page-1",)


def test_oversized_input_is_not_missing(root: AuthorizedRoot) -> None:
    _put(root, _NOTE_PATH, b"x" * 1_000_001)
    with pytest.raises(FilesystemLimitError, match="max_file_bytes"):
        _observe(root)
