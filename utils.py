import ast, os

def chunk_code_by_ast(content: str) -> list:
    tree = ast.parse(content)
    lines = content.split("\n")
    chunks = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.AsyncFunctionDef,ast.FunctionDef, ast.ClassDef)):
            start_line = node.lineno - 1
            end_line = node.end_lineno
            chunk = "\n".join(lines[start_line:end_line])
            chunks.append(chunk)
    return chunks

def extract_global_context(content: str)-> str:
    tree = ast.parse(content)
    lines = content.split("\n")
    context_lines = []
    for node in tree.body:
        if not isinstance(node, (ast.AsyncFunctionDef, ast.FunctionDef, ast.ClassDef)):
            start_line = node.lineno -1
            end_line = node.end_lineno
            context_lines.extend(lines[start_line:end_line])
    return "\n".join(context_lines)

def process_repo(repo_path: str) -> list:
    all_chunks = []
    for root, dirs, files in os.walk(repo_path):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root,file)
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    context = extract_global_context(content)
                    chunks = chunk_code_by_ast(content)

                    for chunk in chunks:
                        combined = context + "\n\n" + chunk
                        all_chunks.append({
                            "filepath": file_path,
                            "content": combined
                        })
    return all_chunks


if __name__ == "__main__":
    repo_chunks = process_repo(r"C:\Users\chira\OneDrive\Desktop\AskMyPdf")
    
    print(f"Total chunks found: {len(repo_chunks)}")
    print()
    
    for chunk in repo_chunks:
        print("File:", chunk["filepath"])
        print(chunk["content"])
        print("---")