# Verifiable Electrical Automation Knowledge Assistant

Injestion container.

## Prerequisites
Docker installed — [Windows](link) | [OS X](link) | [Linux](link)

## Usage

### Run the container
docker run -d -v {your_path_to_pdf_files}:/app/data  injest:1.0


## Environment Variables
During development, set the following two variable in the .env file:

QDRANT_URL=http://localhost:6333  
OLLAMA_URL=http://localhost:11434

When running in docker compose. The above variables are correctly coded in the yaml file.

## Calls other containers
- Qdrant - database container to store embeddings.
- Ollama - calls embedding model.

## Useful File Locations
- `/app/data` — Contains pdf files to injest.



## Software Versions
- python v3.14.11
- Qdrant v1.19.1    