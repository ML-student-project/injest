
from email.mime import text

import ollama

from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.chunking import HybridChunker

from qdrant_client import QdrantClient, models
from fastembed import SparseTextEmbedding
from docling.datamodel.pipeline_options import PdfPipelineOptions

from docling.datamodel.base_models import InputFormat
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from docling_core.types.doc import DoclingDocument
from torch import chunk
from transformers import AutoTokenizer

from uuid import uuid4
import time
from pathlib import Path
import os
import argparse


# ============================================
# CONFIGURATION
# ============================================
opts = PdfPipelineOptions()
opts.do_ocr = False  # skip OCR entirely
opts.generate_page_images = False
opts.generate_picture_images = False
#opts.table_structure_options.do_cell_matching = False   

DOC_PATH="./data"

COLLECTION_NAME = None

OLLAMA_MODEL = "embeddinggemma-2"

DENSE_SIZE = 768

BATCH_SIZE = 32

QDRANT_URL = os.getenv("QDRANT_URL")
OLLAMA_URL = os.getenv("OLLAMA_URL")

#QDRANT_URL = "http://localhost:6333"



# ============================================
# INITIALIZE CLIENTS
# ============================================

# Ollama
ollama_client = ollama.Client(
    host=OLLAMA_URL
)

# Qdrant
client = QdrantClient(
    url=QDRANT_URL
)

# Qdrant BM25 sparse embedding model
sparse_model = SparseTextEmbedding(
    model_name="Qdrant/bm25"
)


def create_collection(collection_name):
    # ============================================
    # CREATE QDRANT COLLECTION
    # ============================================

    if client.collection_exists(collection_name):
        print("Collection already exists.")

    else:
        client.create_collection(
            collection_name=collection_name,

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

        print(f"Collection {collection_name} created.")

def gen_embeddings(chunks):
    print("Generating embeddings and uploading...")


    total_inserted = 0

    print("--Length of chunks is:", len(chunks))    #KT

 

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        inserted = process_batch(
            batch,
            start
        )

        total_inserted += inserted

        print(
            f"Processed {min(start + BATCH_SIZE, len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    print("--------------------------------")

    print("Finished!")
    


    print("Total inserted:", total_inserted)

    print("Collection:", COLLECTION_NAME)

    print("Qdrant points:", client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    ).count)

def convert_file(pdf_file):

    if LOAD_FROM_JSON_FILE:
        # Load a previously saved DoclingDocument from JSON

        # Check if json file exists. Else error
        json_file = pdf_file.name.stem() + ".json"
        if not Path(json_file).exists():
            raise FileNotFoundError(f"{json_file} file not found")
        
        doc = DoclingDocument.load_from_json(json_file)

    else:

        converter = DocumentConverter(    
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=opts)
            }
        )

        result = converter.convert(pdf_file)
        doc = result.document

    return doc

def read_and_chunk_pdf(document_path):

    # ============================================
    # CONVERT PDF USING DOCLING
    # ============================================
    pdf_count = len(list(Path(document_path).glob("*.pdf")))
    if pdf_count == 0:
        print(f"\n\nNo PDF files found in {document_path}. Exiting.")
        exit(1)
    else:
        print(f"\n\nFound {pdf_count} PDF files in {document_path}.")

    for pdf_file in Path(document_path).glob("*.pdf"):

        print(f"Reading {pdf_file}...")
        global COLLECTION_NAME
        COLLECTION_NAME = Path(pdf_file).stem

        global PDF_FILE
        PDF_FILE = pdf_file

 
        create_collection(COLLECTION_NAME)

        doc = convert_file(PDF_FILE)

        # converter = DocumentConverter(    
        #     format_options={
        #         InputFormat.PDF: PdfFormatOption(pipeline_options=opts)
        #     }
        # )

        # result = converter.convert(pdf_file)

        #print(f"result: {result}")
        #KT count table counts
        #table_count = len(result.document.tables)
        #print(f"Number of tables found: {table_count}")

        #doc = result.document

        print("PDF conversion completed.")


        # ============================================
        # CHUNK DOCUMENT
        # ============================================

        print("Creating document chunks...")

        # 1. Load the tokenizer and override its 512 limit to match EmbeddingGemma's 2048 context window
        hf_tokenizer = AutoTokenizer.from_pretrained("google/embeddinggemma-2")
       # hf_tokenizer.model_max_length = 2048 
       # hf_tokenizer.model_max_length = 8000 

        tokenizer = HuggingFaceTokenizer(
            tokenizer=hf_tokenizer,
            max_tokens=DENSE_SIZE,  # Adjust chunk size to your preference (up to 2048)
        )
        chunker = HybridChunker(tokenizer=tokenizer)

        chunks = list(chunker.chunk(doc))

        gen_embeddings(chunks)

# ============================================
# EXTRACT PAGE AND SECTION METADATA
# ============================================

def extract_chunk_metadata(chunk):

    # ----------------------------------------
    # Extract section headings
    # ----------------------------------------

    headings = []

    if chunk.meta.headings:
        headings = chunk.meta.headings

    section = " > ".join(headings) if headings else "Unknown"

    # ----------------------------------------
    # Extract page numbers
    # ----------------------------------------

    page_numbers = []

    for item in chunk.meta.doc_items:

        if hasattr(item, "prov") and item.prov:

            for prov in item.prov:

                if hasattr(prov, "page_no"):

                    page_numbers.append(prov.page_no)

    # Remove duplicate page numbers
    page_numbers = sorted(set(page_numbers))

    # Use the first page as the primary page
    page_number = page_numbers[0] if page_numbers else None

    return {
        "page_number": page_number,
        "page_numbers": page_numbers,
        "section": section
    }

#print("Total chunks:", len(chunks))


# ============================================
# PROCESS CHUNKS IN BATCHES
# ============================================

def process_batch(batch, start_index):

    valid_chunks = [
        chunk
        for chunk in batch
        if chunk.text and chunk.text.strip()
    ]

    if not valid_chunks:
        print("No valid chunks to process.")
        return 0

    texts = [
        chunk.text
        for chunk in valid_chunks
    ]

    #for i, my_text in enumerate(texts):
    #    print(f"Processing text {i}: {my_text}")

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

    for i, chunk in enumerate(valid_chunks):

        #embedded_text = chunker.contextualize(chunk=chunk)  # header-aware row text KT

        text = chunk.text
        #text = embedded_text


        # Extract page and section metadata
        metadata = extract_chunk_metadata(chunk)

        # Convert sparse vector
        sparse_vector = models.SparseVector(
            indices=sparse_vectors[i].indices.tolist(),
            values=sparse_vectors[i].values.tolist()
        )

        point = models.PointStruct(

            id=str(uuid4()),

            vector={

                "dense": dense_vectors[i],

                "text-sparse": sparse_vector
            },

            payload={

                # Document content
                "text": text,

                # controller family
                "controller_family": "",
                
                # Document source
                "source": PDF_FILE.name,

                # Chunk information
                "chunk_index": start_index + i,

                # Page information
                "page_number": metadata["page_number"],
                "page_numbers": metadata["page_numbers"],   # .iloc[-1]  to get last value.

                # Section information
                "section": metadata["section"]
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
# MAIN LOOP
# ============================================
START_TIME = time.perf_counter()

parser = argparse.ArgumentParser(description="Process a file.")
parser.add_argument("--load_from_json", action='store_true', help="Load document from JSON")  # default is False.

args = parser.parse_args()
LOAD_FROM_JSON_FILE = args.load_from_json
print(f"Loading document from JSON: {LOAD_FROM_JSON_FILE}")

read_and_chunk_pdf(DOC_PATH)

elapsed_time = time.perf_counter()  - START_TIME
print(f"Elapsed time : {elapsed_time/60:.6f} minutes")

