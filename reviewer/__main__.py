import sys

from reviewer.chunking.chunking_service import ChunkingService
from reviewer.indexing.indexing_service import IndexingService
from reviewer.repo.change_service import ChangeService
from reviewer.repo.repo_service import RepoNotFoundError, RepoService

if __name__ == "__main__":

    try:
        repo_service = RepoService()
        change_service = ChangeService()
        chunking_service = ChunkingService()
        indexing_service = IndexingService()
        
        slug = "VibeCommitCry/Repo-Reviewer"

        path = repo_service.ensure_repo(slug=slug)
        repo_service.checkout(path, "origin/main")
        print(f"path = {path}\n")

        files = repo_service.get_repo_files(folder=path)
        
        indexed_hashes = indexing_service.get_indexed_files()


        file_changes = change_service.compare(
            repo_files=files, indexed_hashes=indexed_hashes
        )
        
        indexing_service.remove_deleted_chunks(file_changes.deleted)
        
        chunks = chunking_service.chunk_repo_files(file_changes)
        
        indexing_service.index_chunks(chunks)

    except RepoNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
