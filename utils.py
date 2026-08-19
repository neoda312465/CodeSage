import ast, os, hashlib, subprocess, tempfile, stat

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
            file_path = os.path.join(root,file)
            try:
                if file.endswith(".py"):
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    print(f"Read file: {file_path}, length: {len(content)}") 
                    context = extract_global_context(content)
                    chunks = chunk_code_by_ast(content)
                    print(f" -> produced {len(chunks)} chunks")
                    if not chunks and context.strip():
                        all_chunks.append({"filepath":file_path, "content": context})
                    for chunk in chunks:
                        combined = (context + "\n\n" + chunk).strip()
                        all_chunks.append({
                            "filepath": file_path,
                            "content": combined
                            })
                elif file.endswith((".md",".txt")):
                    with open(file_path, "r") as f:
                        content = f.read()
                    print(f"Read file: {file_path}, length: {len(content)}")
                    chunks = chunk_text(content)
                    print(f" -> produced {len(chunks)} chunks")
                    for chunk in chunks:
                        all_chunks.append({
                            "filepath": file_path,
                            "content": chunk
                            })
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
    return all_chunks

def clone_repo(url: str) -> str:
    temp_dir = tempfile.mkdtemp()
    subprocess.run(["git","clone", url, temp_dir],check = True)
    return temp_dir 

def list_functions(repo_path: str) -> list:
    """"
    List all functions in the codebase
    use for counting/listing functions in the codebase, not any semantic questions
    """
    all_functions = []
    for root, dirs, files in os.walk(repo_path):
        for file in files:
            file_path = os.path.join(root,file)
            if file.endswith(".py"):
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                tree = ast.parse(content)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.AsyncFunctionDef,ast.FunctionDef)):
                        all_functions.append({
                            "function": node.name,
                            "filepath": file_path 
                        })
    return all_functions 

def remove_readonly(func, path, excinfo):
    os.chmod(path, stat.S_IWRITE)
    func(path)

def get_hash_file(content: str)-> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def chunk_text(text: str, chunk_size: int = 500, overlap: int=50)-> list:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start: end]
        chunks.append(chunk)
        if end >= len(text):
            end = len(text)
            chunk = text[start:end]

        start += (chunk_size - overlap)
    return chunks