from reviewer.models.chunk import Chunk, SearchResult
from reviewer.retrieval.retrieval_strategy import RetrievalStrategy


class NoRetrievalStrategy(RetrievalStrategy):

    def plan(self, chunks: list[Chunk], amount: int) -> list[SearchResult]:
        return []
