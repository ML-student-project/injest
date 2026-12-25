import json
from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

collection_name = "doc_collection"
output_file = "qdrant_export.json"

all_points = []
offset = None

while True:
    points, next_offset = client.scroll(
        collection_name=collection_name,
        limit=100,
        offset=offset,
        with_payload=True,
        with_vectors=True
    )

    for point in points:
        vector = point.vector

        # Convert Qdrant sparse vectors to JSON-compatible dictionaries
        if isinstance(vector, dict):
            converted = {}

            for name, value in vector.items():
                if isinstance(value, models.SparseVector):
                    converted[name] = {
                        "indices": value.indices,
                        "values": value.values
                    }
                else:
                    converted[name] = value

            vector = converted

        all_points.append({
            "id": point.id,
            "vector": vector,
            "payload": point.payload
        })

    if next_offset is None:
        break

    offset = next_offset

# Save to JSON
with open(output_file, "w", encoding="utf-8") as file:
    json.dump(all_points, file, indent=4)

print(f"Exported {len(all_points)} points")
path=os.getcwd()

print(f"File location: {path}/{OUTPUT_FILE}")