from reviewer.chunking.strategies.chunking_strategy_factory import create_strategy
from reviewer.models.chunk import Chunk
from reviewer.models.repo import FileChange, RepoFile


class ChunkingService:

    def __init__(self):
        self.strategy = create_strategy()
        
    def chunk_repo_files(self, repo_files: list[RepoFile]) -> list[Chunk]:
        chunks = []
        for file in repo_files:
            chunks.extend(self.strategy.chunk_file(file))
        return chunks
    
    def chunk_file_change(self, file_change: FileChange) -> list[Chunk]:
            chunks = []
            for file in file_change.new:
                chunks.extend(self.strategy.chunk_file(file))
    
            for file in file_change.changed:
                chunks.extend(self.strategy.chunk_file(file))
                
            return chunks
