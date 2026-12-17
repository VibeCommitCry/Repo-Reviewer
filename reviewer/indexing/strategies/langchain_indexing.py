from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings

from reviewer.indexing.indexing_strategy import IndexingStrategy
from reviewer.models.chunk import Chunk
from reviewer.models.selection import SearchQuery
from reviewer.models.settings import IndexSettings, IndexSettingsBuilder

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config.yaml"


class LangchainIndexingStrategy(IndexingStrategy):

    def __init__(self, settings: IndexSettings | None = None):
        self.settings = (
            settings or IndexSettingsBuilder.from_yaml(CONFIG_PATH, "langchain").build()
        )
        self.embeddings = PrefixedOllamaEmbeddings(
            document_prefix=self.settings.document_prefix,
            query_prefix=self.settings.query_prefix,
            model=self.settings.embed_model,
            base_url=self.settings.ollama_base_url,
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
        if not chunks:
            return
        docs = self._create_documents(chunks)
        self.vector_store.add_documents(documents=docs, ids=[c.id for c in chunks])

    def remove(self, paths: list[str]) -> None:
        if not paths:
            return

        self.vector_store.delete(where={"source": {"$in": paths}})

    def search(self, queries: list[SearchQuery]) -> list[tuple[Document, float]]:
        documents = []
        for q in queries:
            documents.extend(self.vector_store.similarity_search_with_score(q.text, q.amount))
        return documents

    def file_hashes(self) -> dict[str, str]:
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
                    "id": chunk.id,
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
    document_prefix: str = "search_document: "
    query_prefix: str = "search_query: "

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        prefixed = [f"{self.document_prefix}{text}" for text in texts]
        return super().embed_documents(prefixed)

    def embed_query(self, text: str) -> list[float]:
        return super().embed_query(f"{self.query_prefix}{text}")
