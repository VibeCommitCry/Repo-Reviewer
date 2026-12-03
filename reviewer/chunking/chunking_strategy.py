from abc import ABC, abstractmethod

from reviewer.models.chunk import Chunk
from reviewer.models.repo import RepoFile


class ChunkingStrategy(ABC):

    @abstractmethod
    def chunk_file(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one file into chunks."""

    @abstractmethod
    def chunk_code(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one code into chunks."""

    @abstractmethod
    def chunk_doc(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one doc into chunks."""

    @abstractmethod
    def chunk_other(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one other into chunks."""
