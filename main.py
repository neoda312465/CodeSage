from sentence_transformers import SentenceTransformer
import uuid, chromadb, argparse
from utils import process_repo

embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
chroma_client = chromadb.PersistentClient(path ="./chroma_db")
collection = chroma_client.get_or_create_collection("code_chunks")

def ingest_repo(repo_path: str):
    chunks = process_repo(repo_path)
    documents = [c["content"] for c in chunks]
    metadatas = [{"filepath": c["filepath"]} for c in chunks]
    ids = [str(uuid.uuid4()) for _ in chunks]

    embeddings = embedding_model.encode(documents).tolist()

    collection.add(
        documents=documents,
        embeddings=embeddings,
        ids = ids,
        metadatas=metadatas
    )
    print(f"Ingested {len(chunks)} chunks from {repo_path}")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CodeSage - AI codebase analysis")
    subparsers = parser.add_subparsers(dest="command")

    ingest_parser = subparsers.add_parser("ingest", help="Ingest a codebase")
    ingest_parser.add_argument("repo_path", help="Path to the codebase folder")

    args = parser.parse_args()

    if args.command == "ingest":
        ingest_repo(args.repo_path)
