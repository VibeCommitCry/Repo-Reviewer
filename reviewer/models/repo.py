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
                f"FileChange:\n"
                f"  new: {self.new}\n"
                f"  changed: {self.changed}\n"
                f"  deleted: {self.deleted}\n"
            )
@dataclass            
class FileDiff:
    path: str
    changedLines: set[int]
    chunkText: str