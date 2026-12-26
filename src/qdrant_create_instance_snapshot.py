import asyncio
import subprocess
from pathlib import Path

from qdrant_client import AsyncQdrantClient


CONTAINER_NAME = "qdrant"
BACKUP_DIR = Path("./qdrant_backups")


async def create_instance_snapshot():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    client = AsyncQdrantClient(
        url="http://localhost:6333",
        timeout=600,
    )

    try:
        # Create full Qdrant instance snapshot
        snapshot = await client.create_full_snapshot()

        print(f"Snapshot created: {snapshot.name}")

        # Snapshot path inside Docker container
        container_path = (
            f"/qdrant/snapshots/{snapshot.name}"
        )

        # Destination on host
        local_path = BACKUP_DIR / snapshot.name

        # Copy snapshot from Docker container
        process = await asyncio.create_subprocess_exec(
            "docker",
            "cp",
            f"{CONTAINER_NAME}:{container_path}",
            str(local_path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        stdout, stderr = await process.communicate()

        if process.returncode != 0:
            raise RuntimeError(stderr.decode())

        print(f"Backup saved: {local_path}")
        print(f"Size: {local_path.stat().st_size:,} bytes")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(create_instance_snapshot())