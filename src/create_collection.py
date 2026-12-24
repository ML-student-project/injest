
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

# List all collections
collections = client.get_collections()

# Delete collections
for c in collections.collections:
    if c.name in [ "doc_collection"]:
        print(f"Deleting collection: {c.name}")
        client.delete_collection(collection_name=c.name)




# Create collections

client.create_collection(
    collection_name="doc_collection",
    vectors_config={
        "dense": models.VectorParams(size=768, distance=models.Distance.COSINE),
    },
    sparse_vectors_config={
        "text-sparse": models.SparseVectorParams(),
    },
)
print(f"Created collection: doc_collection")

