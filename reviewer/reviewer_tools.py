from reviewer.chunking.chunking_service import ChunkingService
from reviewer.indexing.indexing_service import IndexingService
from reviewer.repo.change_service import ChangeService
from reviewer.repo.repo_service import RepoService


class ReviewerTools:

    def __init__(self):
        self.repo_service = RepoService()
        self.change_service = ChangeService()
        self.chunking_service = ChunkingService()

    def update(self, slug: str, branch: str = "main") -> None:
        indexing_service = IndexingService(slug=slug)
        
        path = self.repo_service.ensure_repo(slug=slug)
        
        self.repo_service.checkout(path, "origin/" + branch)

        files = self.repo_service.get_repo_files(folder=path)
        indexed_hashes = indexing_service.get_indexed_files()

        file_changes = self.change_service.compare(
            repo_files=files, indexed_hashes=indexed_hashes
        )

        stale_paths = file_changes.deleted + [
            repo_file.path for repo_file in file_changes.changed
        ]
        indexing_service.remove_stale_chunks(paths=stale_paths)

        chunks = self.chunking_service.chunk_repo_files(file_changes)

        indexing_service.index_chunks(chunks=chunks)
    
    def select():
        pass
