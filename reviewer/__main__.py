import sys

from reviewer.repo.repo_service import RepoNotFoundError
from reviewer.reviewer_tools import ReviewerTools

reviewer_tools = ReviewerTools()
slug = "VibeCommitCry/Repo-Reviewer"
pr_number = 3
branch = "development"


def update():
    reviewer_tools.update(slug=slug, branch=branch)
    print("updated index. \n")


def select():
    selection = reviewer_tools.select(pr_number=pr_number, target_branch=branch)
    print(
        f"selected {len(selection.changed_chunks)} changed chunks "
        f"in {len(selection.file_diffs)} files from pr."
    )
    for skipped_file in selection.skipped:
        print(f"skipped {skipped_file.file_diff.path}: {skipped_file.reason.value}\n")
    return selection


def search(chunks):
    search_result = reviewer_tools.search(chunks)
    print(f"searched index found: {len(search_result)} results")
    return search_result


if __name__ == "__main__":
    try:
        update()
        selection = select()
        search_results = search(selection.changed_chunks)

    except RepoNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
