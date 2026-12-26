
import os
import requests
from pathlib import Path
from datetime import datetime

# Qdrant configuration
QDRANT_URL = "http://localhost:6333"
QDRANT_API_KEY = None  # Set API key if authentication is enabled

# Local backup directory
BACKUP_DIR = Path("./qdrant_backups")

# HTTP configuration
HEADERS = {}
if QDRANT_API_KEY:
    HEADERS["api-key"] = QDRANT_API_KEY


def get_collections():
    """Get all Qdrant collections."""
    url = f"{QDRANT_URL}/collections"

    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()

    collections = response.json()["result"]["collections"]

    return [collection["name"] for collection in collections]


def create_snapshot(collection_name):
    """Create a snapshot for a collection."""
    url = (
        f"{QDRANT_URL}/collections/"
        f"{collection_name}/snapshots"
    )

    response = requests.post(
        url,
        headers=HEADERS,
        timeout=300
    )
    response.raise_for_status()

    return response.json()["result"]["name"]


def download_snapshot(collection_name, snapshot_name, backup_dir):
    """Download a collection snapshot."""
    url = (
        f"{QDRANT_URL}/collections/"
        f"{collection_name}/snapshots/"
        f"{snapshot_name}"
    )

    file_path = backup_dir / f"{collection_name}.snapshot"

    with requests.get(
        url,
        headers=HEADERS,
        stream=True,
        timeout=(30, 600)
    ) as response:

        response.raise_for_status()

        with open(file_path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file.write(chunk)

    return file_path


def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    backup_dir = BACKUP_DIR / timestamp
    backup_dir.mkdir(parents=True, exist_ok=True)

    print("Connecting to Qdrant:", QDRANT_URL)

    collections = get_collections()

    print(f"Found {len(collections)} collections")

    for collection in collections:
        print(f"\nProcessing collection: {collection}")

        try:
            # Step 1: Create snapshot
            snapshot_name = create_snapshot(collection)

            print(f"Snapshot created: {snapshot_name}")

            # Step 2: Download snapshot
            file_path = download_snapshot(
                collection,
                snapshot_name,
                backup_dir
            )

            print(f"Downloaded: {file_path}")
            print(f"Size: {file_path.stat().st_size / (1024 * 1024):.2f} MB")

        except requests.RequestException as error:
            print(f"ERROR backing up {collection}: {error}")

        except Exception as error:
            print(f"Unexpected error for {collection}: {error}")

    print("\nBackup process completed!")
    print(f"Backup location: {backup_dir.resolve()}")


if __name__ == "__main__":
    main()
