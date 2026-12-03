# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## How to work with me

I'm building this repo **by hand to learn**. Explain, review and point out problems. Don't write whole files or features unless I ask for the code explicitly. When I do ask, keep the change to what I asked for and tell me what you changed and why.

- Code, comments and docs are in English. Python, snake_case, type hints everywhere.
- I like the structure controller → services → strategies/helpers. Keep to it.
- Run `ruff check` before saying something is done.

## What this is

A command-line code reviewer with RAG. It reviews a pull request (or a branch against `main`) of any GitHub repo. It retrieves related code from a vector index of that repo and asks an LLM for review comments, printed as Markdown.

## Commands

Run from the repo root. The venv is `reviewer\.venv` (Python 3.12).

```
python -m venv reviewer\.venv
reviewer\.venv\Scripts\pip install -r reviewer\requirements-dev.txt   # runtime deps + ruff
reviewer\.venv\Scripts\python -m reviewer          # runs __main__.py (currently a manual test of step 1 up to chunking)
reviewer\.venv\Scripts\ruff check reviewer         # config in reviewer\ruff.toml
```

`python -m reviewer` fetches and force-checks out the cached clone in `repos/`. There are no tests yet.

## Docs

- @docs/review-flow.md: the six-step pipeline
- @docs/key-decisions.md: settled design decisions
- [docs/design-mermaid.md](docs/design-mermaid.md): class diagram per step (the target design, not all built)
- [docs/known-bugs.md](docs/known-bugs.md): open bugs and design drift, not fixed yet

`docs/design-mermaid.md` will not be updated until all six steps are done. Don't update it or suggest updating it before then.


