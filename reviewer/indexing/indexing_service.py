from reviewer.models.chunk import Chunk
from reviewer.indexing.strategies.indexing_strategy_factory import create_strategy


class IndexingService:

    def __init__(self):
        self.strategy = create_strategy()

    def index_chunks(self, chunks: list[Chunk]):
        self.strategy.index(chunks=chunks)

    def get_indexed_files(self) -> dict[str,str]:
        return self.strategy.file_hashes()
