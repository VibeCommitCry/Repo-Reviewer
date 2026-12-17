from reviewer.indexing.indexing_service import IndexingService
from reviewer.models.chunk import Chunk, SearchResult
from reviewer.retrieval.strategies.retrieval_strategy_factory import create_strategy


class RetrievalService:

    def __init__(self, indexing_service: IndexingService):
        self.strategy = create_strategy()
        self.indexing_service = indexing_service

    def retrieve(self, chunks: list[Chunk], amount: int = 5) -> list[SearchResult]:
        queries = self.strategy.plan(chunks, amount)
        results = self.indexing_service.search_index(queries=queries)
        return results
