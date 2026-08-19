from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
import uuid, argparse, torch, shutil, os
from utils import process_repo, get_hash_file, list_functions, clone_repo, remove_readonly

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading embedding model on {device.upper()}")
embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2", model_kwargs={"device": device})
vectorstore = Chroma(
    persist_directory="./chroma_db",
    collection_name="code_chunks",
    embedding_function=embedding_model
)

def ingest_repo(repo_path: str):
    is_cloned = repo_path.startswith("https://") or repo_path.startswith("git@")
    temp_dir = None
    try:
        if is_cloned:
            temp_dir = clone_repo(repo_path)
            repo_path = temp_dir
        chunks = process_repo(repo_path)
        documents = []
        metadatas = []
        ids = []
        skipped = 0
        for c in chunks:
            file_hash = get_hash_file(c["content"])
            existing = vectorstore.get(where={"file_hash":file_hash})
            if existing["ids"]:
                skipped+=1
                continue

            documents.append(c["content"])
            metadatas.append({
                "filepath": c["filepath"],
                "file_hash": file_hash
            })
            ids.append(str(uuid.uuid4()))

        if not documents:
            print(f"Nothing new to Ingest (skipped {skipped} already present chunks)")
            return

        docs_to_add = [
            Document(page_content=doc, metadata=meta)
            for doc, meta in zip(documents, metadatas)
            ]
        vectorstore.add_documents(docs_to_add, ids=ids)
        print(f"Ingested {len(documents)} chunks from {repo_path}")
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, onexc = remove_readonly)

def ask(query: str):
    """
    Answer questions about what the code does.
    Use for semantic/explanatory questions, not counting or listing any structural facts
    """
    llm = OllamaLLM(model = "qwen3:4b")
    docs = vectorstore.similarity_search(query, k=3)
    context = "\n\n".join(doc.page_content for doc in docs)
    prompt = ChatPromptTemplate.from_template(
        "Answer the question based on the context below: \n\n {context} \n\n Question: {question}")

    chain = prompt | llm
    answer = chain.invoke({"context": context, "question": query})
    print(answer)

def print_functions(all_functions: list):
    grouped = {}
    for item in all_functions:
        filepath = item["filepath"]
        if filepath not in grouped:
            grouped[filepath] = []
        grouped[filepath].append(item)

    for filepath, functions in grouped.items():
        print(f"Functions in {filepath}:")
        for func in functions:
            print(f" - {func}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CodeSage - AI codebase analysis")
    subparsers = parser.add_subparsers(dest="command")

    ingest_parser = subparsers.add_parser("ingest", help="Ingest a codebase")
    ingest_parser.add_argument("repo_path", help="Path to the codebase folder")

    ask_parser = subparsers.add_parser("ask", help = "Ask a question about the Codebase")
    ask_parser.add_argument("query", help="Ask a question about the Codebase")

    list_parser = subparsers.add_parser("list_functions", help="List all functions in the codebase")
    list_parser.add_argument("repo_path", help="Path to the codebase folder")

    args = parser.parse_args()

    if args.command == "ingest":
        ingest_repo(args.repo_path)

    elif args.command == "ask":
        ask(args.query)

    elif args.command == "list_functions":
        all_functions = list_functions(args.repo_path)
        print_functions(all_functions)

#print (f"collection count: {vectorstore._collection.count()}")
