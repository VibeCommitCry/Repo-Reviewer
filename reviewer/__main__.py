import sys

from reviewer.repo.repo_service import RepoNotFoundError
from reviewer.reviewer_tools import ReviewerTools

if __name__ == "__main__":

    try:
        reviewer_tools = ReviewerTools()
        slug = "VibeCommitCry/Repo-Reviewer"
        branch = "step-1-repo-service"
        reviewer_tools.update(slug= slug, branch=branch)
        print("updated index.")

    except RepoNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
