# Known bugs

Open bugs that are found but not fixed yet. Remove an entry when it is fixed.

## Step 1: indexing

### Files that produce no chunks are "new" on every run

- **Where:** `reviewer/repo/change_service.py` (`compare`) together with the index
- **What happens:** a file that gives no chunks (for example an empty `.md`) is never stored in Chroma, so it is never in `file_hashes()`. `compare` reports it as new on every run.
- **Impact:** small; the file is chunked again each run, with no result.
- **Status:** ignored for now.

## Step 2: select

### A pure deletion at the end of a chunk can select the wrong chunk

- **Where:** `reviewer/repo/repo_service.py` (`_parse_diff`) together with `ReviewerTools._keep_changed`
- **What happens:** a removed line is marked at `new_line`, the line right after the removed text. If the deleted block was at the very end of a chunk, that line is the first line of the next chunk, so the wrong chunk (or none) is selected.
- **Impact:** small edge case; a deletion-only change may be reviewed without its own chunk.
- **Status:** not fixed. Possible fix: also mark `new_line - 1`, or widen the range by one line.

### `select()` only works after `update()`

- **Where:** `reviewer/reviewer_tools.py` (`select`)
- **What happens:** `select()` uses `self.folder` and the `origin/{base}` ref, both set up by `update()`. Calling `select()` first raises an `AttributeError` on `self.folder`.
- **Impact:** fine for the current flow (`update` always runs first), but the order is an undocumented requirement.
- **Status:** accepted for v1. Possible fix: call `ensure_repo` inside `select()`.

## Design drift (code vs `docs/design-mermaid.md`)

The code is correct; the diagram is not updated yet.

- `ChunkingStrategy` should only declare `chunk_file`. `chunk_code`, `chunk_doc` and `chunk_other` belong as private methods of the strategy.
- `IndexingService` method names (`index_chunks`, `remove_stale_chunks`, `get_indexed_files`) differ from the diagram (`index`, `remove`, `file_hashes`).
- Class names in the diagram (`LangchainStrategy`, `LangChainIndexingStrategy`) differ from the code (`LangchainChunkingStrategy`, `LangchainIndexingStrategy`).
