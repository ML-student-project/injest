
from email.mime import text

import ollama

from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.chunking import HybridChunker

from qdrant_client import QdrantClient, models
from fastembed import SparseTextEmbedding
from docling.datamodel.pipeline_options import PdfPipelineOptions

from docling.datamodel.base_models import InputFormat
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from torch import chunk
from transformers import AutoTokenizer

from uuid import uuid4
import time
from pathlib import Path
import os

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

 
        #create_collection(COLLECTION_NAME)

    
        converter = DocumentConverter(    
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=opts)
            }
        )

        result = converter.convert(pdf_file)

        result.document.save_as_json("./data/" + COLLECTION_NAME + ".json") 

        print("PDF conversion completed.")




# ============================================
# MAIN BATCH LOOP
# ============================================
START_TIME = time.perf_counter()

read_and_chunk_pdf(DOC_PATH)

elapsed_time = time.perf_counter()  - START_TIME
print(f"Elapsed time : {elapsed_time/60:.6f} minutes")

