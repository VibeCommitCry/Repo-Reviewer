from reviewer.indexing.strategies.indexing_strategy_factory import create_strategy
from reviewer.models.chunk import Chunk


class IndexingService:

    def __init__(self):
        self.strategy = create_strategy()

    def index_chunks(self, chunks: list[Chunk]):
        self.strategy.index(chunks=chunks)

    def remove_deleted_chunks(self, paths: list[str]) -> None:
        self.strategy.remove(paths=paths)
        
        for path in paths:
            print(f"path deleted: {path}")

    def get_indexed_files(self) -> dict[str, str]:
        return self.strategy.file_hashes()
