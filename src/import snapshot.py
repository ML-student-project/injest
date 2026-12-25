import requests
from qdrant_client import QdrantClient

QDRANT_URL = "http://localhost:6333"

COLLECTION = "doc_collection"


#-- Drop collection
client = QdrantClient(url=QDRANT_URL)
try:
        client.delete_collection(collection_name=COLLECTION)
        print(f"Deleting collection: {COLLECTION}")
finally:
        pass


SNAPSHOT_PATH = (
    "/qdrant/snapshots/doc_collection/"
    "doc_collection-6449334855260605-2026-12-25-00-13-04-1.snapshot"
)

url = f"{QDRANT_URL}/collections/{COLLECTION}/snapshots/recover"

resp = requests.put(
    url,
    json={
        "location": f"file://{SNAPSHOT_PATH}"
    },
    timeout=300
)

print("HTTP Status:", resp.status_code)
print("Response:", resp.text)

resp.raise_for_status()