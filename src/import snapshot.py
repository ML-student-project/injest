from qdrant_client import QdrantClient
import json

client = QdrantClient(
    url="http://localhost:6333"
)

collection_name = "doc_collection"

# Retrieve all points
points, next_page = client.scroll(
    collection_name=collection_name,
    limit=100,
    with_payload=True,
    with_vectors=True
)

all_points = list(points)

# Retrieve remaining pages
while next_page is not None:
    points, next_page = client.scroll(
        collection_name=collection_name,
        limit=100,
        offset=next_page,
        with_payload=True,
        with_vectors=True
    )
    all_points.extend(points)

# Export to JSON
with open("qdrant_export.json", "w", encoding="utf-8") as f:
    json.dump(
        [point.model_dump(mode="json") for point in all_points],
        f,
        indent=4
    )

print(f"Exported {len(all_points)} points")