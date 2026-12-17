from dataclasses import dataclass

from reviewer.models.chunk import Chunk
from reviewer.models.enums import SkipReasonEnum
from reviewer.models.repo import FileDiff


@dataclass
class SkippedFile:
    file_diff: FileDiff
    reason: SkipReasonEnum


@dataclass
class Selection:
    file_diffs: list[FileDiff]
    changed_chunks: list[Chunk]
    skipped: list[SkippedFile]


@dataclass
class SearchQuery:
    text: str
    amount: int
