"""Bibliography integration failures."""


class BibliographyIntegrationError(RuntimeError):
    """Base failure at a bibliography integration boundary."""


class BibliographyReadError(BibliographyIntegrationError):
    """Raised when a bibliography file cannot be read safely."""


class BibliographyWriteError(BibliographyIntegrationError):
    """Raised when a bibliography file cannot be written safely."""


class BibtexParseError(ValueError):
    """Raised when Pybtex cannot produce a bounded bibliography."""


class BibtexRenderError(ValueError):
    """Raised when Pybtex cannot render a bounded bibliography."""
