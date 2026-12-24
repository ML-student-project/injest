
import ollama

from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.chunking import HybridChunker

from qdrant_client import QdrantClient, models
from fastembed import SparseTextEmbedding
from docling.datamodel.pipeline_options import PdfPipelineOptions

from docling.datamodel.base_models import InputFormat
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from transformers import AutoTokenizer

from uuid import uuid4
import time

# ============================================
# CONFIGURATION
# ============================================
opts = PdfPipelineOptions()
opts.do_ocr = False  # skip OCR entirely
opts.generate_page_images = False
opts.generate_picture_images = False

PDF_FILE = "1756-um543_-en-p.pdf"
#PDF_FILE = "x.pdf"

COLLECTION_NAME = "doc_collection"

OLLAMA_MODEL = "embeddinggemma-2"

DENSE_SIZE = 768

BATCH_SIZE = 32

QDRANT_URL = "http://localhost:6333"


# ============================================
# INITIALIZE CLIENTS
# ============================================

# Ollama
ollama_client = ollama.Client(
    host="http://localhost:11434"
)

# Qdrant
client = QdrantClient(
    url=QDRANT_URL
)

# Qdrant BM25 sparse embedding model
sparse_model = SparseTextEmbedding(
    model_name="Qdrant/bm25"
)


# ============================================
# CREATE QDRANT COLLECTION
# ============================================

if client.collection_exists(COLLECTION_NAME):
    print("Collection already exists.")

else:
    client.create_collection(
        collection_name=COLLECTION_NAME,

        vectors_config={
            "dense": models.VectorParams(
                size=DENSE_SIZE,
                distance=models.Distance.COSINE
            )
        },

        sparse_vectors_config={
            "text-sparse": models.SparseVectorParams(
                index=models.SparseIndexParams(
                    on_disk=False
                )
            )
        }
    )

    print("Collection created.")


# ============================================
# CONVERT PDF USING DOCLING
# ============================================

print("Reading PDF...")
start_time = time.perf_counter()
converter = DocumentConverter(    
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=opts)
    }
)

result = converter.convert(PDF_FILE)

doc = result.document

print("PDF conversion completed.")


# ============================================
# CHUNK DOCUMENT
# ============================================

print("Creating document chunks...")

# 1. Load the tokenizer and override its 512 limit to match EmbeddingGemma's 2048 context window
hf_tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
hf_tokenizer.model_max_length = 2048 
hf_tokenizer.model_max_length = 8000 

tokenizer = HuggingFaceTokenizer(
    tokenizer=hf_tokenizer,
    max_tokens=400,  # Adjust chunk size to your preference (up to 2048)
)
chunker = HybridChunker(tokenizer=tokenizer)

chunks = list(chunker.chunk(doc))

print("Total chunks:", len(chunks))


# ============================================
# PROCESS CHUNKS IN BATCHES
# ============================================

def process_batch(batch, start_index):

    texts = [
        chunk.text
        for chunk in batch
        if chunk.text and chunk.text.strip()
    ]

    if not texts:
        return 0

    # ----------------------------------------
    # Generate DENSE embeddings using Ollama
    # ----------------------------------------

    dense_response = ollama_client.embed(
        model=OLLAMA_MODEL,
        input=texts
    )

    dense_vectors = dense_response["embeddings"]

    # ----------------------------------------
    # Generate SPARSE embeddings using BM25
    # ----------------------------------------

    sparse_vectors = list(
        sparse_model.embed(texts)
    )

    # ----------------------------------------
    # Create Qdrant points
    # ----------------------------------------

    points = []

    for i, text in enumerate(texts):

        # Convert FastEmbed sparse result
        sparse_vector = models.SparseVector(
            indices=sparse_vectors[i].indices.tolist(),
            values=sparse_vectors[i].values.tolist()
        )

        point = models.PointStruct(

            id=str(uuid4()),

            vector={

                # Dense semantic embedding
                "dense": dense_vectors[i],

                # Sparse BM25 embedding
                "text-sparse": sparse_vector
            },

            payload={

                "text": text,

                "source": PDF_FILE,

                "chunk_index": start_index + i
            }
        )

        points.append(point)

    # ----------------------------------------
    # Insert batch into Qdrant
    # ----------------------------------------

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    return len(points)


# ============================================
# MAIN BATCH LOOP
# ============================================

print("Generating embeddings and uploading...")


# total_inserted = 0

# for start in range(0, len(chunks), BATCH_SIZE):

#     batch = chunks[start:start + BATCH_SIZE]

#     inserted = process_batch(
#         batch,
#         start
#     )

#     total_inserted += inserted

#     print(
#         f"Processed {min(start + BATCH_SIZE, len(chunks))}"
#         f"/{len(chunks)} chunks"
#     )

print("--------------------------------")

print("Finished!")
 
elapsed_time = time.perf_counter()  - start_time
print(f"Elapsed time : {elapsed_time/60:.6f} minutes")

print("Total inserted:", total_inserted)

print("Collection:", COLLECTION_NAME)

print("Qdrant points:", client.count(
    collection_name=COLLECTION_NAME,
    exact=True
).count)
