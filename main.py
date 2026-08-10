from sentence_transformers import SentenceTransformer
import torch
import uuid, chromadb, argparse
from utils import process_repo, get_hash_file

# Use the GPU only when the installed PyTorch build supports CUDA.  This keeps
# the program usable with the CPU-only PyTorch package as well.
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading embedding model on {device.upper()}")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2", device=device)
chroma_client = chromadb.PersistentClient(path ="./chroma_db")
collection = chroma_client.get_or_create_collection("code_chunks")

def ingest_repo(repo_path: str):
    chunks = process_repo(repo_path)
    documents = []
    metadatas = []
    ids = []

    for c in chunks:
        file_hash = get_hash_file(c["content"])
        existing = collection.get(where={"file_hash":file_hash})
        if existing["ids"]:
            continue

        documents.append(c["content"])
        metadatas.append({
            "filepath": c["filepath"],
            "file_hash": file_hash
        })
        ids.append(str(uuid.uuid4()))

    if not documents:
        print("Nothing new to Ingest")
        return

    embeddings = embedding_model.encode(documents)
    collection.add(
        documents=documents,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas
        )
    print(f"Ingested {len(documents)} chunks from {repo_path}")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CodeSage - AI codebase analysis")
    subparsers = parser.add_subparsers(dest="command")

    ingest_parser = subparsers.add_parser("ingest", help="Ingest a codebase")
    ingest_parser.add_argument("repo_path", help="Path to the codebase folder")

    args = parser.parse_args()

    if args.command == "ingest":
        ingest_repo(args.repo_path)
