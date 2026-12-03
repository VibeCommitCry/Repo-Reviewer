from reviewer.chunking.strategies.chunking_strategy_factory import create_strategy
from reviewer.models.chunk import Chunk
from reviewer.models.repo import FileChange


class ChunkingService:

    def __init__(self):
        self.strategy = create_strategy()
        
    def chunk_repo_files(self, repo_files: FileChange) -> list[Chunk]:
        chunks = []
        for file in repo_files.new:
            chunks.extend(self.strategy.chunk_file(file))

        for file in repo_files.changed:
            chunks.extend(self.strategy.chunk_file(file))
            
        return chunks
