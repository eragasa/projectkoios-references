from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def test__base_package_import__does_not_import_optional_dependencies() -> None:
    script = """
import subprocess
import sys
class BlockOptionalDependencies:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "pymupdf" or fullname.startswith("pymupdf."):
            raise AssertionError("base import attempted to load PyMuPDF")
        if fullname == "pymongo" or fullname.startswith("pymongo."):
            raise AssertionError("base import attempted to load PyMongo")
        return None
sys.meta_path.insert(0, BlockOptionalDependencies())
def reject_process(*args, **kwargs):
    raise AssertionError("base import attempted to launch a subprocess")
subprocess.Popen = reject_process
import projectkoios.ingestion
assert "pymupdf" not in sys.modules
assert "pytesseract" not in sys.modules
assert "pymongo" not in sys.modules
"""

    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr


def test__missing_optional_dependency__raises_typed_error_on_use() -> None:
    script = """
import sys
class BlockPyMuPdf:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "pymupdf" or fullname.startswith("pymupdf."):
            raise ModuleNotFoundError("blocked optional dependency")
        return None
sys.meta_path.insert(0, BlockPyMuPdf())
from io import BytesIO
from projectkoios.ingestion import (
    PdfDependencyUnavailableError,
    PyMuPdfExtractor,
    SourceDocument,
)
content = b"fixture"
source = SourceDocument.from_bytes(
    content,
    source_id="fixture",
    media_type="application/pdf",
    locator="memory://fixture.pdf",
)
try:
    PyMuPdfExtractor().extract(source, BytesIO(content))
except PdfDependencyUnavailableError:
    pass
else:
    raise AssertionError("missing PyMuPDF was not reported")
"""

    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr


def test__missing_optional_dependency__renderer_raises_typed_error() -> None:
    script = """
import sys
class BlockPyMuPdf:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "pymupdf" or fullname.startswith("pymupdf."):
            raise ModuleNotFoundError("blocked optional dependency")
        return None
sys.meta_path.insert(0, BlockPyMuPdf())
from io import BytesIO
from projectkoios.ingestion import (
    PageRegionSelection,
    PdfDependencyUnavailableError,
    SourceDocument,
)
from projectkoios.ingestion.pdf.adapters.pymupdf.rendering import (
    PyMuPdfRegionRenderer,
)
content = b"fixture"
source = SourceDocument.from_bytes(
    content,
    source_id="fixture",
    media_type="application/pdf",
    locator="memory://fixture.pdf",
)
selection = PageRegionSelection.for_full_page(source, 0)
try:
    PyMuPdfRegionRenderer().render(source, BytesIO(content), (selection,))
except PdfDependencyUnavailableError:
    pass
else:
    raise AssertionError("missing PyMuPDF was not reported")
"""

    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr


def test__equation_enrichment_script__owns_cli_boundary() -> None:
    script = Path(__file__).parents[1] / "scripts/equation_enrichment.py"
    completed = subprocess.run(
        [sys.executable, "-m", "scripts.equation_enrichment", "--help"],
        check=False,
        capture_output=True,
        text=True,
        cwd=script.parents[1],
    )

    assert script.is_file()
    assert completed.returncode == 0
    assert "--pix2tex-executable" in completed.stdout
    assert "--pix2tex-resource" in completed.stdout
    assert "--apply" in completed.stdout
