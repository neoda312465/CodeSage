from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

embedding_function = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

vectorstore = Chroma(
    persist_directory="./chroma_db",
    collection_name="code_chunks",
    embedding_function=embedding_function
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

results = retriever.invoke("authentication")
for i, r in enumerate(results):
    print(f"--- Result {i} (length: {len(r.page_content)}) ---")
    print(r.page_content)
    print()