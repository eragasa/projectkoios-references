"""Private codec for the deprecated v1 document registry wire format."""

from __future__ import annotations

import json

from projectkoios.serialization.contracts import JsonCodec
from projectkoios.serialization.mapping_json import TypedJsonMappingDeserializer


class _RegistryV1JsonCodec(JsonCodec[dict[str, object], str]):
    """Keep v1 JSON text separate from catalog records and identity hashing.

    Notes
    -----
    The registry still owns field validation and reconstruction. Remove this
    codec when the configured API reader switches to exact collection bindings.
    """

    __slots__ = ()

    def serialize(self, record: dict[str, object]) -> str:
        """Render the existing v1 JSON, including literal Unicode.

        Parameters
        ----------
        record : dict[str, object]
            Registry-owned mapping of version and document bindings.

        Returns
        -------
        str
            Sorted, two-space-indented JSON with one trailing newline.
        """
        # The shared writer escapes non-ASCII strings; v1 keeps them literal.
        return (
            json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True)
            + "\n"
        )

    def deserialize(self, wire: str) -> dict[str, object]:
        """Decode registry JSON before References applies the v1 schema.

        Parameters
        ----------
        wire : str
            JSON text for a v1 registry.

        Returns
        -------
        dict[str, object]
            Decoded fields, not yet validated as a registry.

        Raises
        ------
        TypeError
            Decoded data is not a mapping or contains invalid typed values.
        ValueError
            The text cannot be encoded or decoded as strict JSON.
        """
        return dict(TypedJsonMappingDeserializer().deserialize(wire.encode()))
