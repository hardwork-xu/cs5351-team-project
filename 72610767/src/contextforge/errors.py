"""Typed fatal errors for ContextForge. Raised anywhere, converted to exit code 2 only at the CLI boundary."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Sequence

if TYPE_CHECKING:  # pragma: no cover
    from .models import SourceRef


@dataclass
class ContextForgeError(Exception):
    code: str
    message: str
    source_refs: tuple["SourceRef", ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        super().__init__(f"{self.code}: {self.message}")

    @classmethod
    def raise_(cls, code: str, message: str, source_refs: Sequence["SourceRef"] = ()) -> "None":
        refs = tuple(source_refs)
        raise cls(code, message, refs)

