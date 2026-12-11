from enum import Enum
from pathlib import Path


class ChunkTypeEnum(Enum):
    DOC = "doc"
    CODE = "code"
    OTHER = "other"


class SupportedLanguageEnum(Enum):
    PYTHON = ".py"
    PHP = ".php"
    MARKDOWN = ".md"


class SkipReasonEnum(Enum):
    UNSUPPORTED_TYPE = "The extension isn't in SupportedLanguageEnum"
    NOT_READABLE = "The extension is supported, but the file is not valid UTF-8"
    NO_CHANGED_CHUNK = (
        "The file was loaded, but no chunk overlaps a changed line "
        "(an empty file, or changes only in gaps between chunks)"
    )


def valid_language(extension: str) -> SupportedLanguageEnum | SkipReasonEnum:
    """Return the language for an extension, or why it can't be used."""
    try:
        return SupportedLanguageEnum(extension)
    except ValueError:
        return SkipReasonEnum.UNSUPPORTED_TYPE


def valid_utf_8(full_path: Path) -> str | SkipReasonEnum:
    """Return the file's text, or why it can't be read."""
    try:
        return full_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return SkipReasonEnum.NOT_READABLE


def valid_change(path: str, chunked_paths: set[str]) -> SkipReasonEnum | None:
    """Return why a loaded file has nothing to review, or None if it has."""
    if path in chunked_paths:
        return None
    return SkipReasonEnum.NO_CHANGED_CHUNK
