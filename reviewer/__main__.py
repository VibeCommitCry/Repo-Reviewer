import sys

from reviewer.repo.repo_service import RepoNotFoundError
from reviewer.reviewer_tools import ReviewerTools

reviewer_tools = ReviewerTools()
slug = "VibeCommitCry/Repo-Reviewer"
pr_number = 2
branch = "development"


def update():
    reviewer_tools.update(slug=slug, branch=branch)
    print("updated index.")


def select():
    file_diffs, chunks = reviewer_tools.select(
        pr_number=pr_number, target_branch=branch
    )
    print("selected changed files from pr.")



if __name__ == "__main__":
    try:
        update()

        select()

    except RepoNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
