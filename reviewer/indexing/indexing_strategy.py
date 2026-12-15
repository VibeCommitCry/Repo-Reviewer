from abc import ABC, abstractmethod

from reviewer.models.chunk import Chunk, SearchResult
from reviewer.models.selection import SearchQuery


class IndexingStrategy(ABC):

    @abstractmethod
    def index(self, chunks: list[Chunk]):
        """Indexes a list of chunks into the database."""

    @abstractmethod
    def remove(self, paths: list[str]):
        """Removes the match paths from the database."""

    @abstractmethod
    def file_hashes(self) -> dict[str, str]:
        """Compares hashes to prevent re-indexing"""

    @abstractmethod
    def search(self, queries: list[SearchQuery]) -> list[SearchResult]:
        """Compares hashes to prevent re-indexing"""
