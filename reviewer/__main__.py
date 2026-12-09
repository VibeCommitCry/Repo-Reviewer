import sys

from reviewer.repo.repo_service import RepoNotFoundError
from reviewer.reviewer_tools import ReviewerTools


reviewer_tools = ReviewerTools()
slug = "VibeCommitCry/Repo-Reviewer"
branch = "main"


def update():
    reviewer_tools.update(slug=slug, branch=branch)
    print("updated index.")


def search():
    pass

if __name__ == "__main__":
    try:
        update()

    except RepoNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
