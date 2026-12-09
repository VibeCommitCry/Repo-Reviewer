from dataclasses import dataclass

from reviewer.models.enums import SupportedLanguageEnum


@dataclass
class RepoFile:
    content: str
    path: str
    hash: str
    language: SupportedLanguageEnum

    def __repr__(self) -> str:
        return (
            f"RepoFile: "
            f"  path: {self.path}\n"
            # f"  hash: {self.hash}\n"
            # f"  language: {self.language}\n"
            # f"  content: {self.content}\n"
        )


@dataclass
class FileChange:
    new: list[RepoFile]
    changed: list[RepoFile]
    deleted: list[str]

    def __repr__(self) -> str:
        return (
            f"FileChange:"
            f"  new: {self.new}\n"
            f"  changed: {self.changed}\n"
            f"  deleted: {self.deleted}\n"
        )


@dataclass
class FileDiff:
    path: str
    changed_lines: set[int]
    hunk_text: str

    def __repr__(self) -> str:
        return (
            f"FileDiff:"
            f"  path: {self.path}\n"
            f"  changed_lines: {self.changed_lines}\n"
            # f"  hunk_text: {self.hunk_text}\n"
        )
