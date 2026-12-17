from __future__ import annotations

from dataclasses import dataclass

from reviewer.models.enums import ChunkTypeEnum, SupportedLanguageEnum


@dataclass
class Chunk:
    id: str
    hash: str
    file: str
    content: str
    start: int
    end: int
    chunktype: ChunkTypeEnum
    language: SupportedLanguageEnum
    
    @classmethod
    def build_from_metadata(cls, metadata: dict, content: str) -> Chunk:
        """Rebuilds a Chunk from what the index stores (see _create_documents)."""
        return cls(
            id=metadata["id"],
            hash=metadata["hash"],
            file=metadata["source"],
            content=content,
            start=metadata["start"],
            end=metadata["end"],
            chunktype=ChunkTypeEnum(metadata["type"]),
            language=SupportedLanguageEnum(metadata["language"]),
        )

    def __repr__(self) -> str:
            return (
                f" \n Chunk:\n"
                f"      id: {self.id}\n"
                f"      hash: {self.hash}\n"
                f"      file: {self.file}\n"
                f"      start: {self.start}\n"
                f"      end: {self.end}\n"
                f"      chunktype: {self.chunktype}\n"
                
            )
@dataclass
class SearchResult:
    chunk: Chunk
    score: float

@dataclass
class ContextResult:
    pass
