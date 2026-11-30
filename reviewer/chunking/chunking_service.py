from models.chunk import Chunk
from models.repo import RepoFile
from chunking import chunking_strategy

class ChunkingService():
    
    chunking_strategy = 0
    def chunk_repo_files(self, repo_files: list[RepoFile]) -> list[Chunk]:
        pass