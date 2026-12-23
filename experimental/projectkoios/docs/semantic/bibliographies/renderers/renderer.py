"""Deterministic rendering for semantic bibliographies."""

from __future__ import annotations

from ..bibliography import Bibliography


class BibliographyRenderer:
    """Render a semantic bibliography as deterministic BibLaTeX."""

    __slots__ = ()

    def render(self, bibliography: Bibliography) -> str:
        if not isinstance(bibliography, Bibliography):
            raise TypeError("bibliography must be a Bibliography")
        rendered_entries = tuple(
            self._render_entry(
                citekey=entry.citekey,
                entry_type=entry.entry_type.value,
                fields=tuple(
                    (field.name, field.value) for field in entry.fields
                ),
            )
            for entry in bibliography.entries
        )
        if not rendered_entries:
            return ""
        return "\n\n".join(rendered_entries) + "\n"

    @classmethod
    def _render_entry(
        cls,
        *,
        citekey: str,
        entry_type: str,
        fields: tuple[tuple[str, str], ...],
    ) -> str:
        lines = [f"@{entry_type}{{{citekey},"]
        for index, (name, value) in enumerate(fields):
            comma = "," if index < len(fields) - 1 else ""
            lines.append(f"  {name} = {{{cls._escape(value)}}}{comma}")
        lines.append("}")
        return "\n".join(lines)

    @staticmethod
    def _escape(value: str) -> str:
        escapes = {
            "\\": r"\textbackslash{}",
            "{": r"\{",
            "}": r"\}",
        }
        return "".join(escapes.get(character, character) for character in value)
