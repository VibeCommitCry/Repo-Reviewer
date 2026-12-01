from dataclasses import dataclass, replace
from pathlib import Path
from typing import Self

import yaml


@dataclass(frozen=True)
class ChunkSettings:
    code_chunk_size: int = 1000
    code_chunk_overlap: int = 200
    doc_chunk_on_header: bool = True
    headers_to_split_on: tuple[tuple[str, str], ...] = (
        ("#", "Header 1"),
        ("##", "Header 2"),
    )
    doc_chunk_size: int = 1000
    doc_chunk_overlap: int = 100
    other_chunk_size: int = 500
    other_overlap_size: int = 50


class ChunkSettingsBuilder:
    def __init__(self, base_settings: ChunkSettings | None = None):
        self._settings = base_settings or ChunkSettings()

    @classmethod
    def from_yaml(cls, config_path: Path, strategy: str) -> Self:
        with open(config_path, "r", encoding="utf-8") as file:
            config = yaml.safe_load(file) or {}

        raw = (
            config.get("chunking", {})
            .get("strategy", {})
            .get(strategy, {})
            .get("chunksetting", {})
        )

        base = ChunkSettings(
            code_chunk_size=raw.get("code_chunk_size", 1000),
            code_chunk_overlap=raw.get("code_chunk_overlap", 200),
            doc_chunk_on_header=raw.get("doc_chunk_on_header", True),
            headers_to_split_on=tuple(
                tuple(pair)
                for pair in raw.get(
                    "headers_to_split_on", ChunkSettings.headers_to_split_on
                )
            ),
            doc_chunk_size=raw.get("doc_chunk_size", 1000),
            doc_chunk_overlap=raw.get("doc_chunk_overlap", 100),
            other_chunk_size=raw.get("other_chunk_size", 500),
            other_overlap_size=raw.get("other_overlap_size", 50),
        )
        return cls(base)

    def with_code_chunking(self, size: int, overlap: int) -> Self:
        self._settings = replace(
            self._settings,
            code_chunk_size=size,
            code_chunk_overlap=overlap,
        )
        return self

    def with_doc_chunking(self, on_header: bool, size: int, overlap: int) -> Self:
        self._settings = replace(
            self._settings,
            doc_chunk_on_header=on_header,
            doc_chunk_size=size,
            doc_chunk_overlap=overlap,
        )
        return self

    def with_other_chunking(self, size: int, overlap: int) -> Self:
        self._settings = replace(
            self._settings,
            other_chunk_size=size,
            other_overlap_size=overlap,
        )
        return self

    def build(self) -> ChunkSettings:
        return self._settings
