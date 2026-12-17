from abc import ABC, abstractmethod

from reviewer.models.chunk import Chunk
from reviewer.models.selection import SearchQuery


class RetrievalStrategy(ABC):

    @abstractmethod
    def plan(self, chunks: list[Chunk], amount: int)-> list[SearchQuery]:
        """retrieve a list of chunks from the database."""
