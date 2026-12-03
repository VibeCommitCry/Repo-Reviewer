from reviewer.indexing.indexing_service import IndexingService

slug = "VibeCommitCry/Repo-Reviewer"
store = IndexingService(slug=slug).strategy.vector_store
data = store.get(include=["metadatas"])
rows = sorted(
    zip(data["ids"], data["metadatas"]), key=lambda r: (r[1]["source"], r[1]["start"])
)

print("total chunks:", len(rows))
for chunk_id, m in rows:
    print(chunk_id, f'lines {m["start"]}-{m["end"]}', m["hash"][:8])
