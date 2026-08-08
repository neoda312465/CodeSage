## Day-1: Setup and testing
- Setup the folder and repo and did some tests of file parsing from a folder 
- Learned the concept of code chunking using ast

## Day-2: Codebase Ingestion pipeline
- Used os.walk() to traverse a folder tree and find all files
- Used AST module to parse code from file into a tree structure 
- Built AST based code chunking -> Each function/class becomes its own chunk using node.lineno and node.end_lineno to slice exact code lines
- Learned the difference between ast.walk() - which lets us visit every node of the code, no matter how deep it is AND tree.body() - which just visits only the top level statements and not their kids
- Designed a "Global context" using tree,body() which is just all the code import code which is not in a function/class code block, it includes important one line code like imports, variables, dependecies etc.. and used this global context as a header for every chunk in the file so that the system understands what this X function means in a file, or where does this variable used in a function comes from. That's why its called Global context
- Wired up embedding + chroma storage (same as AskMyPdf)
- Added a CLI interface using argparse which lets script understand commands like "python main.py ingest './somefolder'", and it lets us add commands like "ingest" or later "ask"
- Hit a bug which was due to pycache which had old buggy code and was running it and giving the error even though my current code was all good. So learned a lesson that if the code looks good and still throws an error, check if there is any pycache present - delete it and try again and the error should resolve
- For now, CodeSage is python-only cause AST is python specific, Have to Tree-Sitter to make it parse code in every language -> It would be added in future. For now its python-only 
- With this, Ingestion pipeline is done. walk the repo -> chunk it -> get the context -> embed -> store
- Successfully ingested a real codebase (AskMyPdf, 19 chunks) end-to-end.

