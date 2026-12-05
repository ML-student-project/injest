
from langchain_chroma import Chroma

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
from uuid import uuid4
import json
import os

from langchain_chroma import Chroma
from langchain_core.documents import Document
#from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field
from pypdf import PdfReader
from pathlib import Path
import ollama
import time
import chromadb

def  print_elapsed ( start, module):    
    end = time.perf_counter()    
    elapsed_time = end - start
    print(f"Elapsed time - {module}: {elapsed_time:.6f} seconds")
    

embeddings = OllamaEmbeddings(model="embeddinggemma-2")
model = ChatOllama(model="gemma3:1b", temperature=0, timeout=30, max_retries=2)
# Connect to a running ChromaDB server
client = chromadb.HttpClient(
    host="localhost", 
    port=8080
)

start = time.perf_counter()
   
# Load documents from a directory
loader = DirectoryLoader(
    path="./docs",
    glob="**/*.pdf",
    loader_cls=PyPDFLoader,
    show_progress=True
)
documents = loader.load()
print_elapsed ( start, module="loading pages")

start = time.perf_counter()

# Split documents into smaller chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    length_function=len
)
chunks = text_splitter.split_documents(documents)   

print_elapsed ( start, module="splitting documents")
start = time.perf_counter()

# Create and persist the vector store
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="rag_22",
    client=client
)   
print_elapsed ( start, module="creating vector store")