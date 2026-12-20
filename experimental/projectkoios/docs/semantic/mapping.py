"""Generic typed mappings for experimental semantic-document records."""

from __future__ import annotations

import types
from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from typing import Any, cast, get_args, get_origin, get_type_hints

from projectkoios.serialization.enums import StrWireEnum
from projectkoios.serialization.typed_values import SerializableValue


class SemanticRecordMapping:
    """Map one closed semantic dataclass inventory to typed records."""

    __slots__ = ()

    @classmethod
    def encode(cls, value: object) -> Mapping[str, SerializableValue]:
        if not is_dataclass(value) or isinstance(value, type):
            raise TypeError("semantic record must be a dataclass instance")
        result: dict[str, SerializableValue] = {}
        document_profile = getattr(type(value), "document_profile", None)
        if document_profile is not None:
            profile_id = document_profile()
            if type(profile_id) is not str or not profile_id:
                raise TypeError("document profile must be nonempty text")
            result["profile_id"] = profile_id
        json_type = getattr(type(value), "JSON_TYPE", None)
        if json_type is not None:
            if type(json_type) is not str or not json_type:
                raise TypeError("JSON_TYPE must be nonempty built-in text")
            result["type"] = json_type
        for item in fields(value):
            result[item.name] = cls._encode_value(getattr(value, item.name))
        return result

    @classmethod
    def decode[
        RecordT,
    ](
        cls,
        record_type: type[RecordT],
        values: Mapping[str, SerializableValue],
    ) -> RecordT:
        if not isinstance(values, Mapping):
            raise TypeError("semantic record values must be a mapping")
        hints = get_type_hints(record_type, include_extras=True)
        record_fields = fields(cast(Any, record_type))
        expected = {item.name for item in record_fields}
        document_profile = getattr(record_type, "document_profile", None)
        if document_profile is not None:
            if values.get("profile_id") != document_profile():
                raise ValueError("semantic document profile differs")
            expected.add("profile_id")
        json_type = getattr(record_type, "JSON_TYPE", None)
        if json_type is not None:
            if values.get("type") != json_type:
                raise ValueError("semantic record type discriminator differs")
            expected.add("type")
        if set(values) != expected:
            raise ValueError("semantic record fields do not match")
        arguments = {
            item.name: cls._decode_value(hints[item.name], values[item.name])
            for item in record_fields
        }
        return record_type(**arguments)

    @classmethod
    def _encode_value(cls, value: object) -> SerializableValue:
        if isinstance(value, StrWireEnum):
            return value.to_wire()
        if is_dataclass(value) and not isinstance(value, type):
            from projectkoios.docs.semantic.record import AbcSemanticRecord

            if not isinstance(value, AbcSemanticRecord):
                raise TypeError("nested dataclass is not a semantic record")
            return value
        if isinstance(value, tuple):
            return tuple(cls._encode_value(item) for item in value)
        if value is None or type(value) in (bool, int, float, str):
            return cast(SerializableValue, value)
        raise TypeError(
            f"unsupported semantic field value: {type(value).__qualname__}"
        )

    @classmethod
    def _decode_value(cls, annotation: object, value: object) -> Any:
        origin = get_origin(annotation)
        arguments = get_args(annotation)
        if origin in (types.UnionType,):
            if value is None and type(None) in arguments:
                return None
            candidates = tuple(
                item for item in arguments if item is not type(None)
            )
            if isinstance(value, Mapping) and "type" in value:
                discriminator = value["type"]
                for candidate in candidates:
                    if getattr(candidate, "JSON_TYPE", None) == discriminator:
                        return candidate.from_mapping(value)
            failures: list[Exception] = []
            for candidate in candidates:
                try:
                    return cls._decode_value(candidate, value)
                except (TypeError, ValueError) as error:
                    failures.append(error)
            raise TypeError("value does not match the semantic union") from (
                failures[-1] if failures else None
            )
        if origin is tuple:
            if type(value) is not tuple:
                raise TypeError("semantic tuple field must decode as a tuple")
            if len(arguments) == 2 and arguments[1] is Ellipsis:
                return tuple(
                    cls._decode_value(arguments[0], item) for item in value
                )
            if len(value) != len(arguments):
                raise ValueError("fixed semantic tuple length differs")
            return tuple(
                cls._decode_value(item_type, item)
                for item_type, item in zip(arguments, value, strict=True)
            )
        if isinstance(annotation, type) and issubclass(annotation, StrWireEnum):
            if type(value) is not str:
                raise TypeError("semantic enum wire value must be text")
            return annotation.from_wire(value)
        from projectkoios.docs.semantic.record import AbcSemanticRecord

        if isinstance(annotation, type) and issubclass(
            annotation, AbcSemanticRecord
        ):
            if isinstance(value, annotation):
                return value
            if not isinstance(value, Mapping):
                raise TypeError(
                    "nested semantic record must be a record or mapping"
                )
            return annotation.from_mapping(value)
        if annotation is type(None):
            if value is not None:
                raise TypeError("value must be None")
            return None
        if annotation in (bool, int, float, str):
            if type(value) is not annotation:
                raise TypeError(
                    f"semantic scalar must be {annotation.__name__}"
                )
            return value
        raise TypeError(f"unsupported semantic annotation: {annotation!r}")


__all__: tuple[str, ...] = ()
