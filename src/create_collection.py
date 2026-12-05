import chromadb

# Connect to a running ChromaDB server
client = chromadb.HttpClient(
    host="localhost", 
    port=8080
)

# List all collections


# Option 1: Persistent storage (Recommended for production)

collection = client.get_or_create_collection(name="my_collection")

# Option 2: In-memory (Data lost on restart)
# client = chromadb.EphemeralClient()
# collection = client.get_or_create_collection(name="my_collection")

collections = client.list_collections()

# Print collection names
print([c.name for c in collections])

