from reviewer.retrieval.strategies.retrieval_strategy_factory import create_strategy
from reviewer.models.chunk import Chunk, SearchResult
from reviewer.indexing.indexing_service import IndexingService


class RetrievalService:

    def __init__(self, indexing_service: IndexingService):
        self.strategy = create_strategy()
        self.indexing_service = indexing_service

    def retrieve(self, chunks: list[Chunk], amount: int = 5) -> list[SearchResult]:
        queries = self.strategy.plan(chunks, amount)
        results = []
        for q in queries:
            self.indexing_service.search_index(q)
        pass
