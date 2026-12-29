from qdrant_client import QdrantClient, models

client = QdrantClient(url="http://localhost:6333")

points, _ = client.scroll(
    collection_name="1756-td001_-en-p",
    scroll_filter=models.Filter(
        must=[
            models.FieldCondition(
                key="page_number",  # dot notation for nested fields
                match=models.MatchValue(value=6),
            )
        ]
    ),
    limit=10,
    with_payload=True,
    with_vectors=False,
)
for p in points:
    print('-' * 30)   
    print(p.id, p.payload)   