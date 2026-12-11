import hashlib
import re
import subprocess
from pathlib import Path

from reviewer.models.enums import SkipReasonEnum, valid_language, valid_utf_8
from reviewer.models.repo import FileDiff, RepoFile

REPO_URL = "https://github.com/"
CACHE_DIR = Path(__file__).resolve().parents[2] / "repos"

# owner/repo: letters, digits, '-', '_' and '.', exactly one slash
SLUG_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


class RepoNotFoundError(Exception):
    """Raised when a repo can't be cloned or fetched."""


class RepoService:

    def _git(self, repo_path: Path, *args: str) -> str:
        """Run a git command inside repo_path and return its output."""
        result = subprocess.run(
            ["git", "-C", str(repo_path), *args],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        return result.stdout

    def import_file_diff(
        self, folder: Path, base: str, head: str
    ) -> tuple[list[RepoFile], list[FileDiff], dict[str, SkipReasonEnum]]:
        """Return the changed files that could be loaded, every FileDiff,
        and why each of the other changed files could not be loaded."""
        file_diffs = self._parse_diff(
            self._git(folder, "diff", f"origin/{base}...{head}")
        )
        repo_files: list[RepoFile] = []
        load_skips: dict[str, SkipReasonEnum] = {}

        for file_diff in file_diffs:
            loaded = self._load_file(folder=folder, path=file_diff.path)
            if isinstance(loaded, SkipReasonEnum):
                load_skips[file_diff.path] = loaded
            else:
                repo_files.append(loaded)
        return repo_files, file_diffs, load_skips

    def ensure_repo(self, slug: str) -> Path:
        """Clone the repo into the cache, or fetch it if it is already there."""
        if not SLUG_PATTERN.match(slug) or ".." in slug:
            raise ValueError(f"Invalid repo slug: {slug!r}, expected 'owner/repo'")

        folder = CACHE_DIR / slug.replace("/", "__")
        try:
            if (folder / ".git").is_dir():
                self._git(folder, "fetch", "--prune", "origin")
            else:
                folder.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(
                    ["git", "clone", f"{REPO_URL}{slug}.git", str(folder)],
                    check=True,
                    capture_output=True,
                    text=True,
                )
            return folder
        except subprocess.CalledProcessError as e:
            raise RepoNotFoundError(
                f"Could not clone '{slug}'. Check the name, or your access if it is private.\n"
                f"git said: {e.stderr.strip()}"
            ) from e

    def checkout(self, folder: Path, ref: str) -> None:
        """Point the working files at a branch (e.g. 'origin/main') or a PR."""
        self._git(folder, "checkout", "--detach", "--force", ref)

    def checkout_pr(self, folder: Path, pr_number: int) -> None:
        """Fetch a pull request's latest commits and check them out."""
        local_ref = f"pr-{pr_number}"
        self._git(folder, "fetch", "origin", f"+pull/{pr_number}/head:{local_ref}")
        self.checkout(folder, local_ref)

    def get_repo_files(self, folder: Path) -> list[RepoFile]:
        repo_files = []
        for path in self._git(folder, "ls-files", "-z").split("\0"):
            if not path:  # -z leaves an empty entry at the end
                continue
            repo_file = self._load_file(folder=folder, path=path)
            if isinstance(repo_file, RepoFile):
                repo_files.append(repo_file)
        return repo_files

    def _load_file(self, folder: Path, path: str) -> RepoFile | SkipReasonEnum:
        full_path = folder / path
        language = valid_language(full_path.suffix.lower())
        if isinstance(language, SkipReasonEnum):
            return language

        content = valid_utf_8(full_path)
        if isinstance(content, SkipReasonEnum):
            return content

        file_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
        return RepoFile(content=content, path=path, hash=file_hash, language=language)

    def _parse_diff(self, text: str) -> list[FileDiff]:
        """Turn `git diff` output into one FileDiff per changed file."""
        HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")

        file_diffs: list[FileDiff] = []
        path: str | None = None
        changed_lines: set[int] = set()
        hunk_lines: list[str] = []
        new_line = 0
        in_hunk = False

        def save() -> None:
            # Deleted and binary files never get a path, so they are skipped here.
            if path is not None:
                file_diffs.append(
                    FileDiff(
                        path=path,
                        changed_lines=changed_lines,
                        hunk_text="\n".join(hunk_lines),
                    )
                )

        for line in text.splitlines():
            if line.startswith("diff --git "):
                save()
                path, changed_lines, hunk_lines, in_hunk = None, set(), [], False
            elif not in_hunk and line.startswith("+++ "):
                target = line[4:]
                path = (
                    target[2:] if target.startswith("b/") else None
                )  # "/dev/null" = deleted
            elif match := HUNK_HEADER.match(line):
                in_hunk = True
                new_line = int(match.group(1))
                hunk_lines.append(line)
            elif not in_hunk:
                continue  # index, ---, mode and rename lines before the first @@
            elif line.startswith("+"):
                changed_lines.add(new_line)
                new_line += 1
                hunk_lines.append(line)
            elif line.startswith("-"):
                # Removed line: not in the new file, but mark where it was so the
                # chunk around a pure deletion still gets selected.
                changed_lines.add(new_line)
                hunk_lines.append(line)
            elif line.startswith("\\"):
                hunk_lines.append(line)  # "\ No newline at end of file"
            else:
                new_line += 1  # context line (starts with a space, or is empty)
                hunk_lines.append(line)

        save()
        return file_diffs
