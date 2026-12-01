import sys

from reviewer.repo.repo_service import RepoNotFoundError, RepoService
from reviewer.repo.change_service import ChangeService
from reviewer.chunking.chunking_service import ChunkingService

if __name__ == "__main__":

    try:
        repo_service = RepoService()
        change_service = ChangeService()
        chunking_service = ChunkingService()
        slug = "VibeCommitCry/Repo-Reviewer"

        path = repo_service.ensure_repo(slug=slug)
        repo_service.checkout(path, "origin/main")
        print(f"path = {path}\n")

        files = repo_service.get_repo_files(folder=path)
        indexed_hashes = {
            "README.md": "cf8e27960eee6311ca1277b934135b29f3139928c9174a0e1ca093044d9aebd3",
            r"reviewer/__main__.py": "",
            r"reviewer/config.py": "",
            r"reviewer/deleted_file.py": "",
        }

        file_changes = change_service.compare(
            repo_files=files, indexed_hashes=indexed_hashes
        )
        print(file_changes)
        chunks = chunking_service.chunk_repo_files(file_changes)

    except RepoNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
