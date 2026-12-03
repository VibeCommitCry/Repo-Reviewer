# Known bugs

Open bugs that are found but not fixed yet. Remove an entry when it is fixed.

## Step 1: indexing

### Files that produce no chunks are "new" on every run

- **Where:** `reviewer/repo/change_service.py` (`compare`) together with the index
- **What happens:** a file that gives no chunks (for example an empty `.md`) is never stored in Chroma, so it is never in `file_hashes()`. `compare` reports it as new on every run.
- **Impact:** small; the file is chunked again each run, with no result.
- **Status:** ignored for now.

## Design drift (code vs `docs/design-mermaid.md`)

The code is correct; the diagram is not updated yet.

- `ChunkingService` should hold the strategy as a field (made in `__init__`), like `IndexingService`. Now it creates one in every `chunk_repo_files` call.
- `ChunkingStrategy` should only declare `chunk_file`. `chunk_code`, `chunk_doc` and `chunk_other` belong as private methods of the strategy.
- `IndexingService` method names (`index_chunks`, `remove_stale_chunks`, `get_indexed_files`) differ from the diagram (`index`, `remove`, `file_hashes`).
- Class names in the diagram (`LangchainStrategy`, `LangChainIndexingStrategy`) differ from the code (`LangchainChunkingStrategy`, `LangchainIndexingStrategy`).
