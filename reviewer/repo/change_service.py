from reviewer.models.repo import FileChange, RepoFile


class ChangeService:

    def compare(
        self, repo_files: list[RepoFile], indexed_hashes: dict[str, str]
    ) -> FileChange:
        incoming_files = {f.path: f for f in repo_files}

        return FileChange(
            new=self._get_new_files(incoming_files, indexed_hashes),
            changed=self._get_changed_files(incoming_files, indexed_hashes),
            deleted=self._get_deleted_files(incoming_files, indexed_hashes),
        )

    def _get_new_files(
        self, incoming_files: dict[str, RepoFile], indexed_hashes: dict[str, str]
    ) -> list[RepoFile]:
        return [incoming_files[path] for path in incoming_files.keys() - indexed_hashes.keys()]

    def _get_changed_files(
        self, incoming_files: dict[str, RepoFile], indexed_hashes: dict[str, str]
    ) -> list[RepoFile]:
        common_keys = incoming_files.keys() & indexed_hashes.keys()
        return [
            incoming_files[path]
            for path in common_keys
            if incoming_files[path].hash != indexed_hashes[path]
        ]

    def _get_deleted_files(
        self, incoming_files: dict[str, RepoFile], indexed_hashes: dict[str, str]
    ) -> list[str]:
        return list(indexed_hashes.keys() - incoming_files.keys())
