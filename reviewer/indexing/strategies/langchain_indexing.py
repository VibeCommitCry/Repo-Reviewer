from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from reviewer.indexing.indexing_strategy import IndexingStrategy
from reviewer.models.chunk import Chunk
from reviewer.models.settings import IndexSettings, IndexSettingsBuilder

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.yaml"


class LangchainIndexingStrategy(IndexingStrategy):

    def __init__(self, settings: IndexSettings | None = None):
        self.settings = (
            settings or IndexSettingsBuilder.from_yaml(CONFIG_PATH, "langchain").build()
        )
        self.embeddings = PrefixedOllamaEmbeddings(
            model=self.settings.embed_model,
            document_prefix=self.settings.document_prefix,
            query_prefix=self.settings.query_prefix,
        )
        self.vector_store = Chroma(
            collection_name=self.settings.collection_prefix,
            embedding_function=self.embeddings,
            persist_directory=self.settings.persist_directory,
            collection_metadata={
                "hnsw:space": self.settings.distance,
            },
        )

    def index(self, chunks: list[Chunk]) -> None:
        """Indexes a list of chunks into the database."""
        if not chunks:
            return
        docs = self._create_documents(chunks)
        self.vector_store.add_documents(documents=docs, ids=[c.id for c in chunks])

    def remove(self, path: list[str]) -> None:
        """Removes the match paths from the database."""

    def file_hashes(self) -> dict[str, str]:
        """Compares hashes to prevent re-indexing"""
        vectors = self.vector_store.get(include=["metadatas"])
        file_hashes = {}
        for metadata in vectors["metadatas"]:
            file_hashes.update({metadata["source"]: metadata["hash"]})
        return file_hashes

    def _create_documents(self, chunks: list[Chunk]) -> list[Document]:
        return [
            Document(
                page_content=chunk.content,
                metadata={
                    "source": chunk.file,
                    "start": chunk.start,
                    "end": chunk.end,
                    "hash": chunk.hash,
                    "language": chunk.language.value,
                    "type": chunk.chunktype.value,
                },
            )
            for chunk in chunks
        ]


class PrefixedOllamaEmbeddings(OllamaEmbeddings):

    def __init__(self, document_prefix: str, query_prefix: str):
        self.document_prefix = document_prefix
        self.query_prefix = query_prefix

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        prefixed = [f"{self.document_prefix}{text}" for text in texts]
        return super().embed_documents(prefixed)

    def embed_query(self, text: str) -> list[float]:
        return super().embed_query(f"{self.query_prefix}{text}")
