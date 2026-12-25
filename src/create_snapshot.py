from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333", timeout=600)

# Create a snapshot for a single collection
snapshot_info = client.create_snapshot(collection_name="doc_collection")
print(f"Snapshot created: {snapshot_info.name}")

# Or create a full-storage snapshot (all collections + aliases)
full_snapshot = client.create_full_snapshot()   