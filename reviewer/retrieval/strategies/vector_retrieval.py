from reviewer.retrieval.retrieval_strategy import RetrievalStrategy
from reviewer.models.chunk import Chunk
from reviewer.models.selection import SearchQuery 

class VectorRetrievalStrategy(RetrievalStrategy):

    def plan(self, chunks: list[Chunk], amount: int) -> list[SearchQuery]:
        search_queries = []
        for c in chunks:
            search_queries.append(SearchQuery(text=c.content, number=amount))
        return search_queries
