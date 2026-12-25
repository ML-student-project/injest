import json

from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

collection_name = "doc2_collection"

# Load exported JSON
with open("qdrant_export.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# Create collection with dense and sparse vectors
client.create_collection(
    collection_name=collection_name,
    vectors_config={
        "dense": models.VectorParams(
            size=768,
            distance=models.Distance.COSINE
        )
    },
    sparse_vectors_config={
        "text-sparse": models.SparseVectorParams()
    }
)

# Convert JSON records into Qdrant points
points = []

for item in data:

    vector = item["vector"]

    # Convert sparse vectors back into Qdrant objects
    if isinstance(vector, dict):
        converted = {}

        for name, value in vector.items():
            if isinstance(value, dict) and "indices" in value:
                converted[name] = models.SparseVector(
                    indices=value["indices"],
                    values=value["values"]
                )
            else:
                converted[name] = value

        vector = converted

    points.append(
        models.PointStruct(
            id=item["id"],
            vector=vector,
            payload=item["payload"]
        )
    )

# Upload points in batches
client.upload_points(
    collection_name=collection_name,
    points=points,
    batch_size=100
)

print(f"Imported {len(points)} points")

# Verify collection
print(client.count(
    collection_name=collection_name,
    exact=True
))