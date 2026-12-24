import chromadb

# Connect to a running ChromaDB server
client = chromadb.HttpClient(
    host="localhost", 
    port=8080
)

# List all collections
collections = client.list_collections()

# Delete collections
for c in collections:
    if c.name in ["doc_sparse", "doc_dense"]:
        print(f"Deleting collection: {c.name}")
        client.delete_collection(name=c.name)




# Create collections

for c_name in ["doc_sparse", "doc_dense"]:
    print(f"Creating collection: {c_name}")
    collection = client.get_or_create_collection(name=c_name)


