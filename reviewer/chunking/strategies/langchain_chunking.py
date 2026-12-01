import hashlib
from pathlib import Path
from reviewer.chunking.chunking_strategy import ChunkingStrategy
from reviewer.models.repo import RepoFile
from reviewer.models.chunk import Chunk
from reviewer.models.settings import ChunkSettings, ChunkSettingsBuilder
from reviewer.models.enums import SupportedLanguageEnum, ChunkTypeEnum
from langchain_text_splitters import (
    Language,
    RecursiveCharacterTextSplitter,
    MarkdownHeaderTextSplitter,
)

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.yaml"


class LangchainStrategy(ChunkingStrategy):

    def __init__(self, settings: ChunkSettings | None = None):
        self.settings = (
            settings or ChunkSettingsBuilder.from_yaml(CONFIG_PATH, "langchain").build()
        )

    def chunk_file(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one file into chunks, based on its language."""
        match repo_file.language:
            case SupportedLanguageEnum.PYTHON:
                return self.chunk_code(repo_file)
            case SupportedLanguageEnum.MARKDOWN:
                return self.chunk_doc(repo_file)
            case _:
                return self.chunk_other(repo_file)

    def chunk_code(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one code into chunks."""
        splitter = RecursiveCharacterTextSplitter.from_language(
            language=self._get_langchain_language(repo_file.language),
            chunk_size=self.settings.code_chunk_size,
            chunk_overlap=self.settings.code_chunk_overlap,
            add_start_index=True,
        )
        return self._to_chunks(splitter, repo_file, ChunkTypeEnum.CODE)

    def chunk_doc(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one doc on its headers, then cap the size of each section."""
        splitter = RecursiveCharacterTextSplitter.from_language(
            language=self._get_langchain_language(repo_file.language),
            chunk_size=self.settings.doc_chunk_size,
            chunk_overlap=self.settings.doc_chunk_overlap,
            add_start_index=True,
        )
        sections = (
            self._split_on_headers(repo_file.content)
            if self.settings.doc_chunk_on_header
            else [repo_file.content]
        )
        chunks = []
        offset = 0
        for section in sections:
            chunks += self._to_chunks(
                splitter, repo_file, ChunkTypeEnum.DOC, section, offset
            )
            offset += len(section)
        return chunks

    def chunk_other(self, repo_file: RepoFile) -> list[Chunk]:
        """Split one other into chunks."""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.settings.other_chunk_size,
            chunk_overlap=self.settings.other_overlap_size,
            add_start_index=True,
        )
        return self._to_chunks(splitter, repo_file, ChunkTypeEnum.OTHER)

    def _to_chunks(
        self,
        splitter: RecursiveCharacterTextSplitter,
        repo_file: RepoFile,
        chunktype: ChunkTypeEnum,
        text: str | None = None,
        text_offset: int = 0,
    ) -> list[Chunk]:
        """Split the file (or a section of it) and wrap each piece in a Chunk."""
        chunks = []
        for document in splitter.create_documents(
            [repo_file.content if text is None else text]
        ):
            content = document.page_content
            offset = text_offset + document.metadata["start_index"]
            start = repo_file.content.count("\n", 0, offset) + 1  # 1-based line
            chunks.append(
                Chunk(
                    id=f"{repo_file.path}:{offset}",
                    hash=hashlib.sha256(content.encode("utf-8")).hexdigest(),
                    file=repo_file.path,
                    content=content,
                    start=start,
                    end=start + content.count("\n"),
                    chunktype=chunktype,
                    language=repo_file.language,
                )
            )
        return chunks

    def _get_langchain_language(self, language: SupportedLanguageEnum) -> Language:
        """Translate our language enum to LangChain's."""
        match language:
            case SupportedLanguageEnum.PYTHON:
                return Language.PYTHON
            case SupportedLanguageEnum.MARKDOWN:
                return Language.MARKDOWN
            case _:
                raise ValueError(f"No LangChain language for {language}")

    def _split_on_headers(self, content: str) -> list[str]:
        """Cut markdown at the headers MarkdownHeaderTextSplitter finds.

        The splitter rewrites whitespace, so we only use it to find where each
        section starts and then slice the original text.
        """
        splitter = MarkdownHeaderTextSplitter(
            list(self.settings.headers_to_split_on), strip_headers=False
        )
        lines = content.split("\n")

        starts = [0]
        index = 0
        for number, document in enumerate(splitter.split_text(content)):
            wanted = [
                line.strip()
                for line in document.page_content.split("\n")
                if line.strip()
            ]
            for position, text in enumerate(wanted):
                while index < len(lines) and lines[index].strip() != text:
                    index += 1
                if position == 0 and number > 0:
                    starts.append(sum(len(line) + 1 for line in lines[:index]))
                index += 1

        return [
            content[start:end]
            for start, end in zip(starts, starts[1:] + [len(content)])
        ]

    def __repr__(self) -> str:
        return f"Strategy: LangchainStrategy"
