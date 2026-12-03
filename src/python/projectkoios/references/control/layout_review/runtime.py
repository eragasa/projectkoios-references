"""Explicit private runtime roots and descriptor-confined file reads."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .errors import LayoutReviewConfigurationError, LayoutReviewPacketError
from .limits import MAX_RELATIVE_PATH_BYTES

_READ_FLAGS = os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW
_DIRECTORY_FLAGS = _READ_FLAGS | os.O_DIRECTORY


def _require_relative_path(value: str) -> PurePosixPath:
    if (
        type(value) is not str
        or not 1 <= len(value.encode("utf-8")) <= MAX_RELATIVE_PATH_BYTES
        or "\\" in value
        or any(ord(character) < 32 for character in value)
    ):
        raise LayoutReviewPacketError("invalid private relative path")
    relative = PurePosixPath(value)
    if relative.is_absolute() or any(
        part in {"", ".", ".."} for part in relative.parts
    ):
        raise LayoutReviewPacketError(
            "private path must be confined and relative"
        )
    return relative


def _inside(left: Path, right: Path) -> bool:
    try:
        left.relative_to(right)
    except ValueError:
        return False
    return True


@dataclass(frozen=True, slots=True)
class PrivateRuntimeRoot:
    """One exact existing non-Git local runtime directory."""

    path: Path
    label: str
    device: int
    inode: int

    @classmethod
    def authorize(cls, path: Path, *, label: str) -> PrivateRuntimeRoot:
        """Bind an existing directory without accepting symlink aliases."""
        lexical = Path(os.path.abspath(os.fspath(path)))
        try:
            resolved = lexical.resolve(strict=True)
            metadata = lexical.stat(follow_symlinks=False)
        except OSError as error:
            raise LayoutReviewConfigurationError(
                f"{label} is unavailable"
            ) from error
        if lexical != resolved or not stat.S_ISDIR(metadata.st_mode):
            raise LayoutReviewConfigurationError(
                f"{label} must be a real existing directory"
            )
        if metadata.st_uid != os.geteuid() or metadata.st_mode & (
            stat.S_IRWXG | stat.S_IRWXO
        ):
            raise LayoutReviewConfigurationError(
                f"{label} must be operator-owned and private"
            )
        if any(
            (candidate / ".git").exists()
            for candidate in (lexical, *lexical.parents)
        ):
            raise LayoutReviewConfigurationError(
                f"{label} must be outside every Git working tree"
            )
        return cls(
            path=lexical,
            label=label,
            device=metadata.st_dev,
            inode=metadata.st_ino,
        )

    def open_directory_fd(self) -> int:
        """Open and reverify the authorized root descriptor."""
        try:
            descriptor = os.open(self.path, _DIRECTORY_FLAGS)
            metadata = os.fstat(descriptor)
        except OSError as error:
            raise LayoutReviewConfigurationError(
                f"{self.label} cannot be opened safely"
            ) from error
        if metadata.st_dev != self.device or metadata.st_ino != self.inode:
            os.close(descriptor)
            raise LayoutReviewConfigurationError(
                f"{self.label} changed after authorization"
            )
        return descriptor

    def read_bytes(self, relative_path: str, *, max_bytes: int) -> bytes:
        """Read one regular same-device file without following symlinks."""
        relative = _require_relative_path(relative_path)
        root_fd = self.open_directory_fd()
        current_fd = root_fd
        try:
            for component in relative.parts[:-1]:
                next_fd = os.open(
                    component, _DIRECTORY_FLAGS, dir_fd=current_fd
                )
                metadata = os.fstat(next_fd)
                if metadata.st_dev != self.device:
                    os.close(next_fd)
                    raise LayoutReviewPacketError(
                        "private path crosses the authorized filesystem"
                    )
                if current_fd != root_fd:
                    os.close(current_fd)
                current_fd = next_fd
            file_fd = os.open(
                relative.parts[-1], _READ_FLAGS, dir_fd=current_fd
            )
            try:
                metadata = os.fstat(file_fd)
                if (
                    metadata.st_dev != self.device
                    or not stat.S_ISREG(metadata.st_mode)
                    or metadata.st_size < 0
                    or metadata.st_size > max_bytes
                ):
                    raise LayoutReviewPacketError(
                        "private file type or size is not permitted"
                    )
                chunks: list[bytes] = []
                remaining = metadata.st_size
                while remaining:
                    chunk = os.read(file_fd, min(1_048_576, remaining))
                    if not chunk:
                        raise LayoutReviewPacketError(
                            "private file changed during read"
                        )
                    chunks.append(chunk)
                    remaining -= len(chunk)
                if os.read(file_fd, 1):
                    raise LayoutReviewPacketError(
                        "private file grew during read"
                    )
                return b"".join(chunks)
            finally:
                os.close(file_fd)
        except OSError as error:
            raise LayoutReviewPacketError(
                "private file cannot be read safely"
            ) from error
        finally:
            if current_fd != root_fd:
                os.close(current_fd)
            os.close(root_fd)


def require_separate_roots(*roots: PrivateRuntimeRoot) -> None:
    """Reject equal or nested private capability roots."""
    if len(roots) < 2:
        raise ValueError("at least two private roots are required")
    for index, left in enumerate(roots):
        for right in roots[index + 1 :]:
            if _inside(left.path, right.path) or _inside(right.path, left.path):
                raise LayoutReviewConfigurationError(
                    "private roots must be separate and non-overlapping"
                )
