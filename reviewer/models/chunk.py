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

class SearchResult:
    chunk: Chunk
    score: float


class ContextResult:
    pass
