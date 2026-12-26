
#!/usr/bin/env python3

import argparse
import uuid
import json
from qdrant_client import QdrantClient, models


def normalize_config(config):
    """Convert Pydantic configuration to comparable JSON."""
    if hasattr(config, "model_dump"):
        config = config.model_dump(mode="json")
    return json.dumps(config, sort_keys=True, default=str)


def get_vector_config(client, collection_name):
    info = client.get_collection(collection_name)
    params = info.config.params

    return (
        params.vectors,
        params.sparse_vectors,
    )


def merge_collections(
    client,
    destination,
    batch_size=500,
    id_strategy="namespace",
):
    collections = [
        c.name for c in client.get_collections().collections
        if c.name != destination
    ]

    if not collections:
        print("No source collections found.")
        return

    print(f"Source collections: {len(collections)}")

    # Validate vector configurations
    vectors, sparse_vectors = get_vector_config(
        client, collections[0]
    )

    for name in collections[1:]:
        other_vectors, other_sparse = get_vector_config(
            client, name
        )

        if normalize_config(vectors) != normalize_config(other_vectors):
            raise ValueError(
                f"Incompatible vector configuration: {name}"
            )

        if normalize_config(sparse_vectors) != normalize_config(other_sparse):
            raise ValueError(
                f"Incompatible sparse vector configuration: {name}"
            )

    # Create destination collection if necessary
    if not client.collection_exists(destination):
        print(f"Creating destination: {destination}")

        client.create_collection(
            collection_name=destination,
            vectors_config=vectors,
            sparse_vectors_config=sparse_vectors,
        )
    else:
        dest_vectors, dest_sparse = get_vector_config(
            client, destination
        )

        if normalize_config(vectors) != normalize_config(dest_vectors):
            raise ValueError("Destination vector configuration mismatch")

        if normalize_config(sparse_vectors) != normalize_config(dest_sparse):
            raise ValueError("Destination sparse vector configuration mismatch")

    total_copied = 0

    # Copy points from every collection
    for collection in collections:
        print(f"\nProcessing collection: {collection}")

        offset = None
        collection_count = 0

        while True:
            records, next_offset = client.scroll(
                collection_name=collection,
                offset=offset,
                limit=batch_size,
                with_payload=True,
                with_vectors=True,
            )

            if not records:
                break

            points = []

            for record in records:
                # Namespace IDs to avoid collisions between collections
                if id_strategy == "namespace":
                    point_id = str(
                        uuid.uuid5(
                            uuid.NAMESPACE_URL,
                            f"qdrant-merge:{collection}:{record.id}",
                        )
                    )
                else:
                    point_id = record.id

                points.append(
                    models.PointStruct(
                        id=point_id,
                        vector=record.vector,
                        payload=record.payload,
                    )
                )

            client.upsert(
                collection_name=destination,
                points=points,
                wait=True,
            )

            count = len(points)
            collection_count += count
            total_copied += count

            print(
                f"  Copied {collection_count} points",
                end="\r",
                flush=True,
            )

            if next_offset is None:
                break

            offset = next_offset

        print(
            f"  Completed: {collection_count} points"
        )

    print("\n--------------------------------")
    print("MERGE COMPLETED")
    print(f"Destination: {destination}")
    print(f"Collections merged: {len(collections)}")
    print(f"Total points copied: {total_copied}")
    print("--------------------------------")


def main():
    parser = argparse.ArgumentParser(
        description="Merge Qdrant collections"
    )

    parser.add_argument(
        "--url",
        default="http://localhost:6333",
        help="Qdrant URL",
    )

    parser.add_argument(
        "--api-key",
        default=None,
        help="Qdrant API key",
    )

    parser.add_argument(
        "--destination",
        default="doc_collection",
        help="Destination collection name",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=500,
        help="Number of points per batch",
    )

    parser.add_argument(
        "--id-strategy",
        choices=["namespace", "preserve"],
        default="namespace",
        help="namespace avoids ID collisions; preserve keeps original IDs",
    )

    args = parser.parse_args()

    client = QdrantClient(
        url=args.url,
        api_key=args.api_key,
        timeout=120,
    )

    try:
        merge_collections(
            client=client,
            destination=args.destination,
            batch_size=args.batch_size,
            id_strategy=args.id_strategy,
        )
    finally:
        client.close()


if __name__ == "__main__":
    main()
