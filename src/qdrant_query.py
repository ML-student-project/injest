import ollama

from qdrant_client import QdrantClient, models
from fastembed import SparseTextEmbedding

client = QdrantClient(url="http://localhost:6333")
ollama_client = ollama.Client()

MODEL = "embeddinggemma-2"
COLLECTION = "doc_collection"

query = "when designing a system what components to consider?"

# Dense embedding
dense_vector = ollama_client.embed(
    model=MODEL,
    input=f"task: question answering | query: {query}",
).embeddings[0]

# Sparse BM25 embedding
sparse_model = SparseTextEmbedding(
    model_name="Qdrant/bm25"
)

sparse_vector = list(sparse_model.query_embed(query))[0]

# Hybrid search
hits = client.query_points(
    collection_name=COLLECTION,
    prefetch=[
        models.Prefetch(
            query=dense_vector,
            using="dense",
            limit=10,
        ),
        models.Prefetch(
            query=models.SparseVector(
                indices=sparse_vector.indices.tolist(),
                values=sparse_vector.values.tolist(),
            ),
            using="text-sparse",
            limit=10,
        ),
    ],
    query=models.FusionQuery(
        fusion=models.Fusion.RRF
    ),
    limit=3,
    with_payload=True,
).points

# Display results
for hit in hits:
    print(f"\nScore: {hit.score}")

    print("\nPayload / Metadata:")
    for key, value in hit.payload.items():
        if key != "text":
            print(f"{key}: {value}")

    print("\nText:")
    print(hit.payload.get("text"))

    print("-" * 80)