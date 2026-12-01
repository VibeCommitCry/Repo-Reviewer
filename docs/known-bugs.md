# Known bugs

Open bugs that are found but not fixed yet. Remove an entry when it is fixed.

## Step 1: indexing

### Changed files leave stale chunks in the index

- **Where:** `reviewer/indexing/strategies/langchain_indexing.py` (`index`), called from `__main__.py`
- **What happens:** chunk ids are `path:offset`. When a file changes, `add_documents` overwrites the ids that still exist, but chunks at offsets that no longer exist stay in the index. If a file gets shorter, its old tail stays searchable with the old `hash` in its metadata.
- **Side effect:** `file_hashes()` keeps whichever hash it reads last for a path, so change detection can be wrong for that file.
- **Fix:** remove the old chunks of every changed file before indexing it again (`remove(changed paths)`, then `index`).
- **Status:** planned for the next session.

### Files that produce no chunks are "new" on every run

- **Where:** `reviewer/repo/change_service.py` (`compare`) together with the index
- **What happens:** a file that gives no chunks (for example an empty `.md`) is never stored in Chroma, so it is never in `file_hashes()`. `compare` reports it as new on every run.
- **Impact:** small; the file is chunked again each run, with no result.
- **Status:** ignored for now.

## Design drift (code vs `docs/design-mermaid.md`)

The code is correct; the diagram is not updated yet.

- `ChunkingService` should hold the strategy as a field (made in `__init__`), like `IndexingService`. Now it creates one in every `chunk_repo_files` call.
- `ChunkingStrategy` should only declare `chunk_file`. `chunk_code`, `chunk_doc` and `chunk_other` belong as private methods of the strategy.
- `IndexingService` method names (`index_chunks`, `remove_deleted_chunks`, `get_indexed_files`) differ from the diagram (`index`, `remove`, `file_hashes`).
- Class names in the diagram (`LangchainStrategy`, `LangChainIndexingStrategy`) differ from the code (`LangchainChunkingStrategy`, `LangchainIndexingStrategy`).
