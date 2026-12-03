## The six steps

Every review runs all six. `ReviewerTools` is the controller that calls them in order.

| Step | Name | What happens |
|---|---|---|
| 1 | update | `ensure_repo` → `checkout` → `get_repo_files` → `ChangeService.compare(files, indexing.file_hashes())` → `remove(changed + deleted paths)` → chunk new + changed files → `index(chunks)` |
| 2 | select | `git diff` of the PR → `list[FileDiff]` (path, changed line numbers, hunk text) → chunk each changed file **whole** → keep chunks that overlap a changed line → `Selection` |
| 3 | search | `RetrievalService.retrieve(changed_chunks, k)` → the chosen `RetrievalStrategy` calls `IndexingService.search(chunk.content, k + 1)` → `list[SearchResult]`; then drop duplicate ids (keep the highest score) and drop the changed chunks themselves |
| 4 | filter | `ContextService.build(results)` fills a token budget (`len(text) // 4`) in score order → `ContextResult(included, dropped, used_tokens)` |
| 5 | review | **one prompt per changed file**: `PromptService` builds it (templates in `prompts/v1/`), `ReviewService` sends it through a `ModelStrategy` and parses the JSON into the pydantic `ReviewResponse` (retry once on invalid JSON) |
| 6 | result | `ValidationService` keeps only comments whose file and line are on the diff (± a few lines) → `FormatService` with `MarkdownFormatStrategy` |

The full class diagram is `docs/design-mermaid.md`.
