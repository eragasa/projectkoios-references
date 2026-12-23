"""Closed semantic-document rendering targets."""

from projectkoios.serialization.enums import StrWireEnum


class DocumentRendererType(StrWireEnum):
    """Identify one derived document rendering family."""

    MARKDOWN = "markdown"
    LATEX = "latex"
    WEB = "web"
