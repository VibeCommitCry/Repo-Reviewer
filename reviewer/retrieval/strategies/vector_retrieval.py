from reviewer.models.chunk import Chunk
from reviewer.models.selection import SearchQuery
from reviewer.retrieval.retrieval_strategy import RetrievalStrategy


class VectorRetrievalStrategy(RetrievalStrategy):

    def plan(self, chunks: list[Chunk], amount: int) -> list[SearchQuery]:
        search_queries = []
        for c in chunks:
            search_queries.append(SearchQuery(text=c.content, amount=amount + 1))
        return search_queries
