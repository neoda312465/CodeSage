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

## Day-3: Duplicate detection, Handling non-py files
- Added the same duplicate detection mechanism from AskMyPdf.
- I noticed my current project only handles python files and not the other files which a repo contains like ".md",".txt" files which are also essential parts of a repo, so I modified the process_repo function by adding an elif block to process the non-python files too
- After modifying the function, hit an error which was -> the code in the elif part (meant for non-python files) was processing python files which shouldn't be possible but it was happening, I checked everything, the code's logic looked right, I cleaned the old stale pycache and chromadb but the output was same, if it threw an error - that would be easy to handle BUT no, everything was working but in wrong way...
- After a whole lot of thinking and debugging, the error was due to wrong variable value assigned, file_path was created and assigned value INSIDE if block meaning if the loop hits a file endswith .py, that path would be assigned to file_path and never gets updated and that old value is again used in elif block, means the file_path is still of a python file and thats why all the procsessing of elif block was done on python files rather that non-python files. I know it sounds confusing but I its hard to explain it by just writing, anyways the error was solved by moving the file_path line OUTSIDE of if block and still inside the for block so that it changes for every file rather than staying same for all files and just changing for python files. (I hope, this is making sense to the reader...) 
- Fixed the code, then its working and now CodeSage also process non-python files.
- Tested it again on AskMyPdf repo after cleaning chromadb and it ingested the repo perfectly (Ingested 50 chunks now, including the non-python files...)
- Testes the Duplicate detection logic by ingesting the same repo again (AskMyPdf) and it worked too ("Nothing new to Ingest").

## Day-4: Migration, sub-command creation
- Replaced all the old raw chromadb, embedding model, collcetion code to langchain's wrappers -> langchain_chroma, langchain_huggingface etc..
- Wired and verified the ask CLI command and tested it against on the AskMyPdf folder
- Added another command - list_functions which lists all the functions present in the codebase, but before that, it formats the functions to be printed as functions grouped file-wise and then prints them. This is a first non-semantic tool.

## Day-5: Added Repo ingestion
- Up until now, CodeSage could ingest local files/folders not any repo. Now you can point it to any repo and it can ingest it and handle it the same way like it handles local files.
- Added clone-repo using subprocess, tempfile. The repo is cloned into a temp_folder using subprocess and then temp_folder's path becomes the repo_path and then it's handled as always in process_repo() after that the temp_folder gets deleted as it has no use now.
- Everything (Ingestion, duplication detection, chunking etc) was working fine but there was an error in the cleanup of the temp_files because windows don't give permission to delete files which are marked by git as read_only. git marks package files as read_only so that they don't get deleted easily and that's why it was throwing an error in deleting those files.
- simple os.unlink() can't remove that read_only mark and that's why I used onexc which removed the read_only mark and then the file is simple and that same logic would work on it now and it gets deleted without any problem.
- So, now the actual Ingestion pipeline is complete, now you give CodeSage any repo or local folder, it will ingest, parse, chunk, embedd - bascially everything what the ingestion pipeline does but now with github repo too, and only the temp_files created for cloned repo will be deleted in the end and not the local files sitting on your system.
## Day-6: Light coding session
- Changed the local LLM model from llama3.2:3b to qwen3:4b as an upgrade.
- qwen3:4b is better cause it has 4 billion parameters and that's what my lappy could handle right now, it has better overall capabilities than llama3.2:3b.
- Learned about docstring - small potato stuff, its just a description of what the function does for the llm to understand so that it can choose which function to call during tool-calling.
- so this session was just a bit of upgrade for current CodeSage cause I'm tired now... Good Night. 