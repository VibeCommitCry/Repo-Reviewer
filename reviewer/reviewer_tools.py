from pathlib import Path

from reviewer.chunking.chunking_service import ChunkingService
from reviewer.indexing.indexing_service import IndexingService
from reviewer.models.chunk import Chunk, SearchResult
from reviewer.models.enums import SkipReasonEnum, valid_change
from reviewer.models.repo import FileDiff
from reviewer.models.selection import Selection, SkippedFile
from reviewer.repo.change_service import ChangeService
from reviewer.repo.repo_service import RepoService
from reviewer.retrieval.retrieval_service import RetrievalService


class ReviewerTools:

    def __init__(self):
        self.repo_service = RepoService()
        self.change_service = ChangeService()
        self.chunking_service = ChunkingService()
        self.retrieval_service = None
        self.indexing_service = None
        self.folder: Path

    def update(self, slug: str, branch: str = "main") -> None:
        self.indexing_service = IndexingService(slug=slug)

        self.folder = self.repo_service.ensure_repo(slug=slug)

        self.repo_service.checkout(self.folder, "origin/" + branch)

        files = self.repo_service.get_repo_files(folder=self.folder)
        indexed_hashes = self.indexing_service.get_indexed_files()

        file_changes = self.change_service.compare(
            repo_files=files, indexed_hashes=indexed_hashes
        )

        stale_paths = file_changes.deleted + [
            repo_file.path for repo_file in file_changes.changed
        ]
        self.indexing_service.remove_stale_chunks(paths=stale_paths)

        chunks = self.chunking_service.chunk_file_change(file_changes)

        self.indexing_service.index_chunks(chunks=chunks)

    def select(self, pr_number: int = 2, target_branch: str = "main") -> Selection:

        self.repo_service.checkout_pr(folder=self.folder, pr_number=pr_number)

        repo_files, file_diffs, load_skips = self.repo_service.import_file_diff(
            folder=self.folder, base=target_branch, head=f"pr-{pr_number}"
        )
        chunks = self.chunking_service.chunk_repo_files(repo_files)
        kept = self._keep_changed(chunks=chunks, file_diffs=file_diffs)

        reviewable, skipped = self._split_reviewable(
            file_diffs=file_diffs, load_skips=load_skips, kept=kept
        )
        return Selection(file_diffs=reviewable, changed_chunks=kept, skipped=skipped)

    def search(self, chunks: list[Chunk]) -> list[SearchResult]:
        self.retrieval_service = RetrievalService(
            indexing_service=self.indexing_service
        )
        return self.retrieval_service.retrieve(chunks)

    def _split_reviewable(
        self,
        file_diffs: list[FileDiff],
        load_skips: dict[str, SkipReasonEnum],
        kept: list[Chunk],
    ) -> tuple[list[FileDiff], list[SkippedFile]]:
        """Split the diffs into files to review and files skipped with a reason."""
        chunked_paths = {chunk.file for chunk in kept}
        reviewable: list[FileDiff] = []
        skipped: list[SkippedFile] = []

        for file_diff in file_diffs:
            reason = load_skips.get(file_diff.path) or valid_change(
                path=file_diff.path, chunked_paths=chunked_paths
            )
            if reason is None:
                reviewable.append(file_diff)
            else:
                skipped.append(SkippedFile(file_diff=file_diff, reason=reason))
        return reviewable, skipped

    def _keep_changed(
        self, chunks: list[Chunk], file_diffs: list[FileDiff]
    ) -> list[Chunk]:
        """Keep the chunks that contain at least one changed line of their own file."""
        changed_by_path = {diff.path: diff.changed_lines for diff in file_diffs}
        return [
            chunk
            for chunk in chunks
            if any(
                chunk.start <= line <= chunk.end
                for line in changed_by_path.get(chunk.file, set())
            )
        ]
