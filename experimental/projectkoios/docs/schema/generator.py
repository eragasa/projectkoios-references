"""Deterministic JSON Schema generation for semantic documents."""

from __future__ import annotations

import types
from dataclasses import Field, fields, is_dataclass
from typing import Any, get_args, get_origin, get_type_hints

from projectkoios.docs.semantic.documents.document import Document
from projectkoios.docs.semantic.record import AbcSemanticRecord
from projectkoios.serialization.enums import StrWireEnum

_JSON_SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"


class SemanticDocumentSchemaGenerator:
    """Generate an exact wire schema from the Python semantic data objects."""

    __slots__ = ("_definitions", "_active")

    def __init__(self) -> None:
        self._definitions: dict[str, dict[str, object]] = {}
        self._active: set[type[object]] = set()

    @classmethod
    def generate(
        cls,
        document_type: type[Document],
    ) -> dict[str, object]:
        if not issubclass(document_type, Document):
            raise TypeError("document_type must extend Document")
        generator = cls()
        root = generator._schema_for_record(document_type)
        return {
            "$schema": _JSON_SCHEMA_URI,
            "$id": (
                "https://projectkoios.com/specs/json/"
                + document_type.SCHEMA_ID.removeprefix("projectkoios.docs.")
                + "/schema/v"
                + document_type.SCHEMA_VERSION.split(".", 1)[0]
                + "/schema.json"
            ),
            "title": document_type.__name__,
            **root,
            "$defs": {
                name: generator._definitions[name]
                for name in sorted(generator._definitions)
            },
        }

    def _schema_for_record(
        self,
        record_type: type[object],
    ) -> dict[str, object]:
        name = record_type.__name__
        if name in self._definitions or record_type in self._active:
            return {"$ref": f"#/$defs/{name}"}
        if not is_dataclass(record_type) or not issubclass(
            record_type, AbcSemanticRecord
        ):
            raise TypeError("semantic schema records must be typed dataclasses")
        self._active.add(record_type)
        hints = get_type_hints(record_type, include_extras=True)
        properties: dict[str, object] = {}
        required: list[str] = []
        document_profile = getattr(record_type, "document_profile", None)
        if document_profile is not None:
            properties["profile_id"] = {"const": document_profile()}
            required.append("profile_id")
        json_type = getattr(record_type, "JSON_TYPE", None)
        if json_type is not None:
            properties["type"] = {"const": json_type}
            required.append("type")
        for item in fields(record_type):
            properties[item.name] = self._schema_for_field(
                item,
                hints[item.name],
            )
            required.append(item.name)
        self._active.remove(record_type)
        self._definitions[name] = {
            "type": "object",
            "additionalProperties": False,
            "properties": properties,
            "required": required,
        }
        return {"$ref": f"#/$defs/{name}"}

    def _schema_for_field(
        self,
        item: Field[Any],
        annotation: object,
    ) -> dict[str, object]:
        schema = self._schema_for_annotation(annotation)
        constraints = item.metadata.get("json_schema")
        if constraints is None:
            return schema
        if not isinstance(constraints, dict) or not all(
            type(key) is str for key in constraints
        ):
            raise TypeError(
                "json_schema field metadata must be a string mapping"
            )
        if self._is_tuple_annotation(annotation):
            properties = schema.get("properties")
            if not isinstance(properties, dict):
                raise TypeError("tuple schema properties are unavailable")
            array_schema = properties.get("items")
            if not isinstance(array_schema, dict):
                raise TypeError("tuple item-array schema is unavailable")
            array_schema.update(constraints)
            item_constraints = item.metadata.get("json_schema_items")
            if item_constraints is not None:
                if not isinstance(item_constraints, dict) or not all(
                    type(key) is str for key in item_constraints
                ):
                    raise TypeError(
                        "json_schema_items metadata must be a string mapping"
                    )
                item_schema = array_schema.get("items")
                if not isinstance(item_schema, dict):
                    raise TypeError("tuple item schema is unavailable")
                item_schema.update(item_constraints)
            return schema
        schema.update(constraints)
        return schema

    def _schema_for_annotation(self, annotation: object) -> dict[str, object]:
        origin = get_origin(annotation)
        arguments = get_args(annotation)
        if origin is types.UnionType:
            return {
                "oneOf": [
                    self._schema_for_annotation(argument)
                    for argument in arguments
                ]
            }
        if origin is tuple:
            if len(arguments) == 2 and arguments[1] is Ellipsis:
                array: dict[str, object] = {
                    "type": "array",
                    "items": self._schema_for_annotation(arguments[0]),
                }
            else:
                array = {
                    "type": "array",
                    "prefixItems": [
                        self._schema_for_annotation(argument)
                        for argument in arguments
                    ],
                    "items": False,
                    "minItems": len(arguments),
                    "maxItems": len(arguments),
                }
            return {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "__projectkoios_type__": {"const": "tuple"},
                    "items": array,
                },
                "required": ["__projectkoios_type__", "items"],
            }
        if isinstance(annotation, type) and issubclass(annotation, StrWireEnum):
            return {
                "type": "string",
                "enum": [member.to_wire() for member in annotation],
            }
        if isinstance(annotation, type) and issubclass(
            annotation, AbcSemanticRecord
        ):
            return self._schema_for_record(annotation)
        if annotation is type(None):
            return {"type": "null"}
        if annotation is bool:
            return {"type": "boolean"}
        if annotation is int:
            return {"type": "integer"}
        if annotation is float:
            return {"type": "number"}
        if annotation is str:
            return {"type": "string", "pattern": "\\S"}
        raise TypeError(
            f"unsupported semantic schema annotation: {annotation!r}"
        )

    @staticmethod
    def _is_tuple_annotation(annotation: object) -> bool:
        return get_origin(annotation) is tuple
