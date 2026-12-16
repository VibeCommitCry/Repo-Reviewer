from reviewer.indexing.strategies.indexing_strategy_factory import create_strategy
from reviewer.models.chunk import Chunk, SearchResult
from reviewer.models.selection import SearchQuery


class IndexingService:

    def __init__(self, slug: str):
        self.strategy = create_strategy(slug)

    def index_chunks(self, chunks: list[Chunk]):
        self.strategy.index(chunks=chunks)

    def remove_stale_chunks(self, paths: list[str]) -> None:
        self.strategy.remove(paths=paths)

    def get_indexed_files(self) -> dict[str, str]:
        return self.strategy.file_hashes()

    def search_index(self, queries: list[SearchQuery]) -> list[SearchResult]:
        return self.strategy.search(queries)
