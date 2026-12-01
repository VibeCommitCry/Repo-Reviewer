# Designs in mmd

## step 1 update

```mermaid
---
title: 'Step 1: save the repo as vectors (update)'
---
classDiagram
    direction LR

    class ReviewerTools {
        +update(repo_path)
    }
    class RepoService {
        +ensure_repo(slug) Path
        +checkout(folder, ref)
        +checkout_pr(folder, pr_number)
        +get_repo_files(folder) List~RepoFile~
        +import_file_diff(folder, base, head) List~RepoFile~, List~FileDiff~
        -load_file(folder, path) RepoFile
        -parse_diff(text) List~FileDiff~
        -git(folder, args) str
    }
    class RepoFile {
        +path: str
        +content: str
        +hash: str
        +language: SupportedLanguageEnum
    }
    class SupportedLanguageEnum {
        <<enumeration>>
        PYTHON
        PHP
        MARKDOWN
    }
    class ChangeService {
        +compare(repo_files, indexed_hashes) FileChange
    }
    class FileChange {
        +new: List~RepoFile~
        +changed: List~RepoFile~
        +deleted: List~str~
    }
    class ChunkingService {
        -strategy: ChunkingStrategy
        +chunk_file(repo_file) List~Chunk~
    }
    class ChunkingStrategy {
        <<interface>>
        +chunk_file(repo_file) List~Chunk~
    }
    class CustomChunkingStrategy {
        -chunk_code(repo_file) List~Chunk~
        -chunk_doc(repo_file) List~Chunk~
        -chunk_other(repo_file) List~Chunk~
    }
    class LangchainStrategy
    class Chunk {
        +file: str
        +content: str
        +start: int
        +end: int
        +id: str
        +chunktype: ChunkTypeEnum
        +language: SupportedLanguageEnum
        +hash: str
    }
    class ChunkTypeEnum {
        <<enumeration>>
        CODE
        DOC
        OTHER
    }
    class IndexingService {
        -strategy: IndexingStrategy
        +index(chunks)
        +remove(paths)
        +search(query, k) List~SearchResult~
        +file_hashes() dict
    }
    class IndexingStrategy {
        <<interface>>
        +index(chunks)
        +remove(paths)
        +search(query, k) List~SearchResult~
        +file_hashes() dict
    }
    class ChromaIndexingStrategy {
        -embed_chunks(chunks)
        -embed_query(query)
    }
    class LangChainIndexingStrategy
    class SearchResult {
        +chunk: Chunk
        +score: float
    }

    ReviewerTools --> RepoService
    ReviewerTools --> ChangeService
    ReviewerTools --> ChunkingService
    ReviewerTools --> IndexingService
    ChunkingService o-- ChunkingStrategy
    ChunkingStrategy <|.. CustomChunkingStrategy
    ChunkingStrategy <|.. LangchainStrategy
    IndexingService o-- IndexingStrategy
    IndexingStrategy <|.. ChromaIndexingStrategy
    IndexingStrategy <|.. LangChainIndexingStrategy
    ChangeService ..> FileChange : returns
    FileChange --> RepoFile
    RepoFile --> SupportedLanguageEnum
    Chunk --> ChunkTypeEnum
    Chunk --> SupportedLanguageEnum
    SearchResult --> Chunk
    RepoService ..> RepoFile : creates
    ChangeService ..> RepoFile : uses
    ChunkingStrategy ..> Chunk : creates
    ChunkingService ..> FileChange : uses
    ChunkingStrategy ..> RepoFile : uses
    IndexingStrategy ..> Chunk : stores
    IndexingStrategy ..> SearchResult : returns
```


## step 2 select

```mermaid
---
title: 'Step 2: pick the changed chunks (select)'
---
classDiagram
    direction LR

    class ReviewerTools {
        +select(base, head) Selection
        -keep_changed(chunks, file_diff) List~Chunk~
    }
    class RepoService {
        +ensure_repo(slug) Path
        +checkout(folder, ref)
        +checkout_pr(folder, pr_number)
        +get_repo_files(folder) List~RepoFile~
        +import_file_diff(folder, base, head) List~RepoFile~, List~FileDiff~
        -load_file(folder, path) RepoFile
        -parse_diff(text) List~FileDiff~
        -git(folder, args) str
    }
    class RepoFile {
        +path: str
        +content: str
        +hash: str
        +language: SupportedLanguageEnum
    }
    class FileDiff {
        +path: str
        +changed_lines: set~int~
        +hunk_text: str
    }
    class Selection {
        +file_diffs: List~FileDiff~
        +changed_chunks: List~Chunk~
    }
    class ChunkingService {
        -strategy: ChunkingStrategy
        +chunk_file(repo_file) List~Chunk~
    }
    class ChunkingStrategy {
        <<interface>>
        +chunk_file(repo_file) List~Chunk~
    }
    class Chunk {
        +file: str
        +content: str
        +start: int
        +end: int
        +id: str
        +chunktype: ChunkTypeEnum
        +language: SupportedLanguageEnum
        +hash: str
    }

    ReviewerTools --> RepoService
    ReviewerTools --> ChunkingService
    ChunkingService o-- ChunkingStrategy
    Selection --> FileDiff
    Selection --> Chunk
    ReviewerTools ..> Selection
    RepoService ..> RepoFile : creates
    RepoService ..> FileDiff : creates
    ChunkingStrategy ..> Chunk : creates
    ChunkingService ..> RepoFile : uses
```

## step 3 search

```mermaid
---
title: 'Step 3: find related code (search)'
---
classDiagram
    direction LR

    class ReviewerTools {
        +search(changed) List~SearchResult~
    }
    class RetrievalService {
        -indexing: IndexingService
        -strategy: RetrievalStrategy
        +retrieve(changed, k) List~SearchResult~
        -filter(results, changed) List~SearchResult~
    }
    class RetrievalStrategy {
        <<interface>>
        +retrieve(chunks, index, k) List~SearchResult~
    }
    class VectorSearchStrategy
    class CallerSearchStrategy
    class NoRetrievalStrategy
    class IndexingService {
        -strategy: IndexingStrategy
        +index(chunks)
        +remove(paths)
        +search(query, k) List~SearchResult~
        +file_hashes() dict
    }
    class SearchResult {
        +chunk: Chunk
        +score: float
    }
    class Chunk {
        +file: str
        +content: str
        +start: int
        +end: int
        +id: str
        +chunktype: ChunkTypeEnum
        +language: SupportedLanguageEnum
        +hash: str
    }

    ReviewerTools --> RetrievalService
    RetrievalService --> IndexingService : passes into strategy
    RetrievalService o-- RetrievalStrategy
    RetrievalStrategy <|.. VectorSearchStrategy
    RetrievalStrategy <|.. CallerSearchStrategy
    RetrievalStrategy <|.. NoRetrievalStrategy
    SearchResult --> Chunk
    RetrievalStrategy ..> SearchResult : returns
```

## step 4 filter

```mermaid
---
title: 'Step 4: pick what goes in the prompt (filter)'
---
classDiagram
    direction LR

    class ReviewerTools {
        +build_context(results) ContextResult
    }
    class RetrievalService {
        -indexing: IndexingService
        -strategy: RetrievalStrategy
        +retrieve(changed, k) List~SearchResult~
        -filter(results, changed) List~SearchResult~
    }
    class ContextService {
        -token_budget: int
        +build(results) ContextResult
        -estimate_tokens(text) int
    }
    class ContextResult {
        +included: List~SearchResult~
        +dropped: List~SearchResult~
        +used_tokens: int
    }
    class SearchResult {
        +chunk: Chunk
        +score: float
    }

    ReviewerTools --> RetrievalService
    ReviewerTools --> ContextService
    ContextResult --> SearchResult
    ContextService ..> ContextResult : creates
```

## step 5 review

```mermaid
---
title: 'Step 5: ask the model for a review (review)'
---
classDiagram
    direction LR

    class ReviewerTools {
        +review(file_diff, changed, context) List~ReviewComment~
    }
    class ReviewService {
        -model: ModelStrategy
        -prompts: PromptService
        +send_review_request(context, file_diff, changed) List~ReviewComment~
        -parse_response(raw) ReviewResponse
    }
    class PromptService {
        -prompt_folder: path
        +wrap_diff(context, file_diff, changed) InputModel
        -wrap_code(chunk) str
        -wrap_doc(chunk) str
        -wrap_other(chunk) str
        -strip_markers(text) str
    }
    class InputModel {
        +related_code
        +project_conventions
        +categories
        +diff
        +changed_code
    }
    class ModelStrategy {
        <<interface>>
        +complete(prompt) str
    }
    class OpenAICompatibleStrategy
    class ClaudeStrategy
    class ReviewResponse {
        +comments: List~ReviewComment~
    }
    class ReviewComment {
        +file: str
        +line: int
        +category: CategoryEnum
        +severity: SeverityEnum
        +message: str
        +evidence: List~str~
    }
    class CategoryEnum {
        <<enumeration>>
        BUG
        SECURITY
        PERFORMANCE
        CONVENTION
    }
    class SeverityEnum {
        <<enumeration>>
        HIGH
        MEDIUM
        LOW
    }
    class FileDiff {
        +path: str
        +changed_lines: set~int~
        +hunk_text: str
    }
    class ContextResult {
        +included: List~SearchResult~
        +dropped: List~SearchResult~
        +used_tokens: int
    }
    class Chunk {
        +file: str
        +content: str
        +start: int
        +end: int
        +id: str
        +chunktype: ChunkTypeEnum
        +language: SupportedLanguageEnum
        +hash: str
    }

    ReviewerTools --> ReviewService
    ReviewService --> PromptService
    PromptService ..> InputModel : creates
    ReviewService o-- ModelStrategy
    ModelStrategy <|.. OpenAICompatibleStrategy
    ModelStrategy <|.. ClaudeStrategy
    ReviewResponse *-- ReviewComment
    ReviewComment --> CategoryEnum
    ReviewComment --> SeverityEnum
    ReviewService ..> ReviewResponse : parses
    ReviewService ..> ReviewComment : returns
    PromptService ..> FileDiff : uses
    PromptService ..> ContextResult : uses
    PromptService ..> Chunk : uses
```

## step 6 result

```mermaid
---
title: 'Step 6: check and show the comments (result)'
---
classDiagram
    direction LR

    class ReviewerTools {
        +result(comments, file_diffs)
    }
    class ValidationService {
        +validate_response(comments, file_diffs) List~ReviewComment~
        -validate_diff(comments, file_diffs) List~ReviewComment~
    }
    class FormatService {
        -strategy: FormatStrategy
        +format(comments) str
    }
    class FormatStrategy {
        <<interface>>
        +format(comments) str
    }
    class MarkdownFormatStrategy
    class ReviewComment {
        +file: str
        +line: int
        +category: CategoryEnum
        +severity: SeverityEnum
        +message: str
        +evidence: List~str~
    }
    class FileDiff {
        +path: str
        +changed_lines: set~int~
        +hunk_text: str
    }

    ReviewerTools --> ValidationService
    ReviewerTools --> FormatService
    FormatService o-- FormatStrategy
    FormatStrategy <|.. MarkdownFormatStrategy
    ValidationService ..> FileDiff : uses
    FormatStrategy ..> ReviewComment : uses
```